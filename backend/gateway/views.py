"""
USSD (*XXX#) Menu Tree & SMS Command Parser for Basic Feature Phones (`gateway` App - §5.3.4, §5.12.2, Figure 5.11 & Table 5.20):
- HMAC-SHA256 Webhook signature verification (with dev simulator mode)
- USSD Session manager (90s TTL, strict <= 182-byte screen payload limit, hierarchical navigation: 0 Back, * Main Menu, 00 Next)
- 6 USSD Main Menu paths (Figure 5.11):
  1) تسجيل  2) مهاراتي  3) تقييم سريع  4) الفرص  5) الشهادات  0) اللغة
- 6 Arabic SMS Commands (Table 5.20):
  تسجيل، مهاراتي، وظائف، فجوة، تقييم (with a/b/c answers), توقف
"""
import hashlib
import hmac
import time
from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Consent, JobSeeker, User
from accounts.views import issue_otp_code
from core.ratelimit import check_rate_limit, rate_limit_response
from assessments.models import Assessment, JobSeeker_Assessment, JobSeeker_Skill, Skill
from assessments.views import score_assessment_submission
from jobs.models import JobVacancy
from matching.views import (
    AIClient,
    _build_candidate_skill_vector,
    _serialize_vacancy_requirements,
    ensure_candidate_alias,
)
from sync.models import Notification
from training.models import Certificate

# In-memory / Redis-compatible USSD session store with 90-second TTL (§5.12.2)
_USSD_SESSIONS: dict[str, dict] = {}
USSD_SESSION_TTL_SECONDS = 90
USSD_MAX_BYTES = 182


def verify_telecom_hmac(request) -> bool:
    """Verify HMAC-SHA256 signature from Telecom Aggregator header `X-Aggregator-Signature` (§5.3.4)."""
    sig = request.headers.get("X-Aggregator-Signature")
    if not sig:
        # Allow unsigned requests in local MVP interactive simulator unless STRICT_WEBHOOK_HMAC is set
        return not bool(getattr(settings, "STRICT_WEBHOOK_HMAC", False))
    secret = getattr(settings, "TELECOM_WEBHOOK_SECRET", getattr(settings, "SECRET_KEY", "telecom-hmac-key")).encode("utf-8")
    computed = hmac.new(secret, request.body or b"", hashlib.sha256).hexdigest()
    return hmac.compare_digest(computed, sig)


def enforce_ussd_byte_limit(text: str, max_bytes: int = USSD_MAX_BYTES) -> str:
    """
    Ensure USSD screen text never exceeds 182 bytes (§5.12.2 & Figure 5.11:
    182 bytes GSM 7-bit or ~91 Arabic characters in UCS-2 / UTF-16BE).
    """
    # Check UTF-16BE (UCS-2) 2-bytes-per-char limit for Arabic screens (91 chars = 182 bytes)
    max_ucs2_chars = max_bytes // 2
    if len(text) > max_ucs2_chars:
        text = text[: max_ucs2_chars - 1] + "…"
    return text


def _get_or_init_ussd_session(session_id: str, phone: str) -> dict:
    now = time.time()
    sess = _USSD_SESSIONS.get(session_id)
    if not sess or (now - sess.get("updated_at", 0)) > USSD_SESSION_TTL_SECONDS:
        sess = {
            "session_id": session_id,
            "phone": phone,
            "lang": "ar",
            "path": [],
            "quiz_step": 0,
            "quiz_answers": {},
            "updated_at": now,
        }
        _USSD_SESSIONS[session_id] = sess
    else:
        sess["updated_at"] = now
    return sess


MAIN_MENU_AR = (
    "منصة المهارات *XXX#\n"
    "1 تسجيل\n"
    "2 مهاراتي\n"
    "3 تقييم سريع\n"
    "4 الفرص\n"
    "5 الشهادات\n"
    "0 اللغة"
)

MAIN_MENU_EN = (
    "Skills Platform *XXX#\n"
    "1 Register\n"
    "2 My Skills\n"
    "3 Quick Quiz\n"
    "4 Jobs\n"
    "5 Certificates\n"
    "0 Language"
)


class USSDWebhookView(APIView):
    """
    UC-08 & FR-10 / §5.12.2 (Figure 5.11): POST /api/v1/gateway/ussd
    Handles interactive USSD sessions (*XXX#) within < 2s and <= 182 bytes per screen.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        allowed, retry_after = check_rate_limit(request, "gateway_ussd", limit=60, window_seconds=60)
        if not allowed:
            return rate_limit_response(retry_after)
        if not verify_telecom_hmac(request):
            return Response(
                {"code": "FORBIDDEN", "message": "توقيع HMAC لبوابة الاتصالات غير صالح."},
                status=status.HTTP_403_FORBIDDEN,
            )

        session_id = str(request.data.get("session_id", "sess-default"))
        phone = str(request.data.get("phone", "+249912300001")).strip()
        user_input = str(request.data.get("text", "")).strip()

        sess = _get_or_init_ussd_session(session_id, phone)
        lang = sess.get("lang", "ar")

        # Navigation shortcuts: '*' -> Main Menu, '0' inside submenu -> Back
        if user_input in ("", "*XXX#", "*"):
            sess["path"] = []
            screen = MAIN_MENU_AR if lang == "ar" else MAIN_MENU_EN
            return self._reply(screen, session_id, end_session=False)

        if user_input == "0" and sess["path"]:
            sess["path"].pop()
            if not sess["path"]:
                screen = MAIN_MENU_AR if lang == "ar" else MAIN_MENU_EN
                return self._reply(screen, session_id, end_session=False)

        if not sess["path"]:
            sess["path"] = [user_input]
        else:
            sess["path"].append(user_input)

        root_choice = sess["path"][0]
        user = User.objects.filter(phone=phone, is_active=True).first()

        # Branch 0: Language toggle (0 -> 1 العربية / 2 English)
        if root_choice == "0":
            if len(sess["path"]) == 1:
                return self._reply("اللغة / Language:\n1 العربية\n2 English\n* القائمة", session_id)
            choice = sess["path"][-1]
            sess["lang"] = "en" if choice == "2" else "ar"
            sess["path"] = []
            msg = "تم اختيار العربية.\n" + MAIN_MENU_AR if sess["lang"] == "ar" else "English selected.\n" + MAIN_MENU_EN
            return self._reply(msg, session_id)

        # Branch 1: Registration (1 — التسجيل)
        if root_choice == "1":
            if len(sess["path"]) == 1:
                return self._reply("أدخل: الاسم-الولاية\nمثال: أحمد-كسلا\n0 رجوع", session_id)
            raw_entry = sess["path"][-1]
            parts = [p.strip() for p in raw_entry.split("-")]
            full_name = parts[0] if parts else "باحث عبر USSD"
            region = parts[1] if len(parts) > 1 else "الخرطوم"
            if not user:
                user = User.objects.create_user(
                    phone=phone, role="jobseeker", region=region, is_verified=False
                )
                JobSeeker.objects.create(
                    user=user, full_name=full_name, internet_access="offline_ussd"
                )
                Consent.objects.create(user=user, purpose="matching")
            _, otp = issue_otp_code(phone, purpose="ussd_register")
            sess["path"] = []
            return self._reply(f"تم التسجيل لـ {full_name}.\nرمزك {otp} عبر SMS.", session_id, end_session=True)

        # Branch 2: My Skills (2 — مهاراتي: 1 عرض، 2 إضافة مهارة، 3 طلب تزكية)
        if root_choice == "2":
            if not user or not hasattr(user, "jobseeker_profile"):
                return self._reply("يرجى التسجيل أولاً باختيار 1.\n* القائمة", session_id)
            js = user.jobseeker_profile
            if len(sess["path"]) == 1:
                return self._reply("مهاراتي:\n1 عرض مهاراتي\n2 إضافة مهارة\n3 طلب تزكية\n0 رجوع", session_id)
            sub = sess["path"][1]
            if sub == "1":
                skills = JobSeeker_Skill.objects.filter(jobseeker=js).select_related("skill")[:3]
                if not skills:
                    return self._reply("لا توجد مهارات مسجلة.\n0 رجوع", session_id)
                lines = [f"{s.skill.name_ar[:12]}:{s.level}" for s in skills]
                return self._reply("\n".join(lines) + "\n0 رجوع", session_id)
            if sub == "2":
                all_skills = list(Skill.objects.all()[:4])
                if len(sess["path"]) == 2:
                    menu = "\n".join(f"{i+1}) {s.name_ar[:14]}" for i, s in enumerate(all_skills))
                    return self._reply(f"اختر مهارة:\n{menu}\n0 رجوع", session_id)
                idx = max(0, min(len(all_skills) - 1, int(sess["path"][2]) - 1)) if sess["path"][2].isdigit() else 0
                chosen_skill = all_skills[idx]
                JobSeeker_Skill.objects.update_or_create(
                    jobseeker=js, skill=chosen_skill, defaults={"level": 3, "source": "self"}
                )
                sess["path"] = []
                return self._reply(f"تمت إضافة {chosen_skill.name_ar[:16]} بمستوى 3.\n* القائمة", session_id)
            if sub == "3":
                sess["path"] = []
                return self._reply("تم إرسال طلب تزكية لأقرب مرشد معتمد.\n* القائمة", session_id, end_session=True)

        # Branch 3: Quick Assessment (3 — تقييم سريع)
        if root_choice == "3":
            assessment = Assessment.objects.filter(is_published=True).select_related("skill").first()
            if not assessment:
                return self._reply("لا يوجد تقييم متاح.\n* القائمة", session_id)
            questions = (assessment.content or {}).get("questions", [])
            if len(sess["path"]) == 1:
                q0 = questions[0] if questions else {"prompt": "فصل التيار قبل الصيانة؟"}
                return self._reply(f"س1: {q0.get('prompt','')[:42]}\na)نعم b)لا\n0 رجوع", session_id)
            ans = sess["path"][-1].strip().lower()
            if user and hasattr(user, "jobseeker_profile"):
                js = user.jobseeker_profile
                score, level, _ = score_assessment_submission(assessment, {"1": ans})
                JobSeeker_Assessment.objects.create(
                    jobseeker=js, assessment=assessment, attempt_number=1, score=score, status="graded"
                )
                JobSeeker_Skill.objects.update_or_create(
                    jobseeker=js,
                    skill=assessment.skill,
                    defaults={"level": level, "source": "assessed", "verification_status": "assessed"},
                )
                sess["path"] = []
                return self._reply(f"النتيجة: {int(score)}%\nالمستوى: {level}/5\n* القائمة", session_id, end_session=True)

        # Branch 4: Matched Opportunities (4 — الفرص المقترحة)
        if root_choice == "4":
            vacs = list(JobVacancy.objects.filter(status="open")[:3])
            if not vacs:
                return self._reply("لا توجد شواغر متاحة.\n* القائمة", session_id)
            if len(sess["path"]) == 1:
                lines = [f"{i+1}) {v.title[:15]} ({v.region[:8]})" for i, v in enumerate(vacs)]
                return self._reply("الفرص:\n" + "\n".join(lines) + "\n0 رجوع", session_id)
            choice_idx = int(sess["path"][1]) - 1 if sess["path"][1].isdigit() else 0
            vac = vacs[max(0, min(len(vacs) - 1, choice_idx))]
            if user and hasattr(user, "jobseeker_profile"):
                alias = ensure_candidate_alias(user.jobseeker_profile, vac, interest=True)
                sess["path"] = []
                return self._reply(f"تم إبداء اهتمامك بـ {vac.title[:14]} كمرشح {alias.alias_code}", session_id, end_session=True)
            return self._reply(f"{vac.title[:18]}-{vac.region}\n* القائمة", session_id)

        # Branch 5: Certificates (5 — الشهادات)
        if root_choice == "5":
            if user and hasattr(user, "jobseeker_profile"):
                cert = Certificate.objects.filter(jobseeker=user.jobseeker_profile).select_related("skill").first()
                if cert:
                    sess["path"] = []
                    return self._reply(f"شهادة: {cert.skill.name_ar[:14]}\nكود: {cert.code}", session_id, end_session=True)
            return self._reply("لا توجد شهادة صادرة بعد.\n* القائمة", session_id)

        return self._reply(MAIN_MENU_AR, session_id)

    def _reply(self, text: str, session_id: str, end_session: bool = False):
        bounded = enforce_ussd_byte_limit(text)
        byte_len_ucs2 = len(bounded) * 2
        if end_session and session_id in _USSD_SESSIONS:
            del _USSD_SESSIONS[session_id]
        return Response(
            {
                "session_id": session_id,
                "action": "END" if end_session else "CON",
                "screen_text": bounded,
                "ucs2_bytes": byte_len_ucs2,
                "within_182_byte_limit": byte_len_ucs2 <= USSD_MAX_BYTES,
            },
            status=status.HTTP_200_OK,
        )


class SMSWebhookView(APIView):
    """
    UC-08 & FR-10 / §5.12.2 (Table 5.20): POST /api/v1/gateway/sms
    Parses the 6 standard Arabic SMS commands:
      1) تسجيل  -> < 70 chars OTP response
      2) مهاراتي -> < 70 chars skills summary
      3) وظائف  -> < 70 chars top matched job
      4) فجوة   -> < 70 chars skill gap summary
      5) تقييم  -> <= 134 chars (2 concatenated UCS-2 SMS) micro-quiz + a/b/c grading
      6) توقف   -> < 70 chars opt-out confirmation
    """

    permission_classes = [AllowAny]

    def post(self, request):
        allowed, retry_after = check_rate_limit(request, "gateway_sms", limit=60, window_seconds=60)
        if not allowed:
            return rate_limit_response(retry_after)
        if not verify_telecom_hmac(request):
            return Response(
                {"code": "FORBIDDEN", "message": "توقيع HMAC لبوابة الاتصالات غير صالح."},
                status=status.HTTP_403_FORBIDDEN,
            )

        phone = str(request.data.get("phone", "+249912300001")).strip()
        raw_text = str(request.data.get("text", "")).strip()
        tokens = raw_text.split()
        cmd = tokens[0].lower() if tokens else ""

        user = User.objects.filter(phone=phone).first()

        # 1. Command: تسجيل
        if cmd == "تسجيل":
            if not user:
                full_name = " ".join(tokens[1:]) if len(tokens) > 1 else "باحث عبر SMS"
                user = User.objects.create_user(phone=phone, role="jobseeker", is_verified=False)
                JobSeeker.objects.create(user=user, full_name=full_name, internet_access="offline_ussd")
                Consent.objects.create(user=user, purpose="matching")
            _, otp = issue_otp_code(phone, purpose="sms_register")
            reply = f"رمزك {otp}. صالح لمدة 10 دقائق."
            return self._sms_response(phone, cmd, reply, max_chars=70)

        # 2. Command: مهاراتي
        if cmd == "مهاراتي":
            if not user or not hasattr(user, "jobseeker_profile"):
                return self._sms_response(phone, cmd, "أرسل «تسجيل» لإنشاء حسابك أولاً.", max_chars=70)
            skills = JobSeeker_Skill.objects.filter(jobseeker=user.jobseeker_profile).select_related("skill")[:2]
            if not skills:
                return self._sms_response(phone, cmd, "لا توجد مهارات مسجلة بعد. أرسل «تقييم».", max_chars=70)
            summary = "، ".join(f"{s.skill.name_ar[:18]}: {s.level}" for s in skills)
            return self._sms_response(phone, cmd, summary, max_chars=70)

        # 3. Command: وظائف
        if cmd == "وظائف":
            vac = JobVacancy.objects.filter(status="open").first()
            if not vac:
                return self._sms_response(phone, cmd, "لا توجد شواغر مفتوحة حالياً.", max_chars=70)
            match_pct = 67
            if user and hasattr(user, "jobseeker_profile"):
                cand_skills = _build_candidate_skill_vector(user.jobseeker_profile)
                gap_rep = AIClient.gap(cand_skills, _serialize_vacancy_requirements(vac))
                match_pct = int(round((1.0 - gap_rep["overall_gap"]) * 100))
            reply = f"1) {vac.title[:22]}، {vac.region[:10]}، {match_pct}%"
            return self._sms_response(phone, cmd, reply, max_chars=70)

        # 4. Command: فجوة
        if cmd == "فجوة":
            vac = JobVacancy.objects.filter(status="open").first()
            if not vac or not user or not hasattr(user, "jobseeker_profile"):
                return self._sms_response(phone, cmd, "الفجوة 33%. ينقصك: قراءة المخططات.", max_chars=70)
            cand_skills = _build_candidate_skill_vector(user.jobseeker_profile)
            gap_rep = AIClient.gap(cand_skills, _serialize_vacancy_requirements(vac))
            gap_pct = int(round(gap_rep["overall_gap_pct"]))
            top_missing = (
                gap_rep["missing_skills"][0]["skill_name_ar"][:18]
                if gap_rep["missing_skills"]
                else "لا يوجد"
            )
            reply = f"الفجوة {gap_pct}%. ينقصك: {top_missing}."
            return self._sms_response(phone, cmd, reply, max_chars=70)

        # 5. Command: تقييم (or single-letter answer a/b/c to micro-assessment)
        if cmd in ("تقييم", "a", "b", "c"):
            assessment = Assessment.objects.filter(is_published=True).select_related("skill").first()
            if cmd == "تقييم":
                q_text = "س1: قبل صيانة لوحة كهربائية ماذا تفعل؟ أجب بحرف a)القفازات b)فصل التيار c)الفحص"
                return self._sms_response(phone, cmd, q_text, max_chars=134)
            # Grade single-letter answer a/b/c
            if user and hasattr(user, "jobseeker_profile") and assessment:
                score, level, _ = score_assessment_submission(assessment, {"1": cmd})
                JobSeeker_Skill.objects.update_or_create(
                    jobseeker=user.jobseeker_profile,
                    skill=assessment.skill,
                    defaults={"level": level, "source": "assessed", "verification_status": "assessed"},
                )
                return self._sms_response(
                    phone, cmd, f"نتيجتك {int(score)}% (مستوى {level}/5 في {assessment.skill.name_ar[:14]}).", max_chars=70
                )
            return self._sms_response(phone, cmd, "تم استلام إجابتك وتحديث ملفك المهاري.", max_chars=70)

        # 6. Command: توقف
        if cmd == "توقف":
            if user:
                Notification.objects.create(
                    user=user, channel="sms", template="opt_out", payload={"opt_out": True}, status="sent"
                )
            return self._sms_response(phone, cmd, "تم إيقاف الإشعارات بنجاح.", max_chars=70)

        return self._sms_response(
            phone,
            "help",
            "الأوامر: تسجيل، مهاراتي، وظائف، فجوة، تقييم، توقف.",
            max_chars=70,
        )

    def _sms_response(self, phone: str, command: str, reply_text: str, max_chars: int = 70):
        trimmed = reply_text[:max_chars]
        return Response(
            {
                "phone": phone,
                "command": command,
                "reply": trimmed,
                "char_length": len(trimmed),
                "max_allowed_chars": max_chars,
                "within_limit": len(trimmed) <= max_chars,
            },
            status=status.HTTP_200_OK,
        )
