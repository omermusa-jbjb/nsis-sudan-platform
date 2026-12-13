/**
 * NSIS — National Skill Intelligence System (Republic of Sudan)
 * Bilingual i18n Dictionary, Sudanese Universities Catalog, 10-Specialization
 * Domain Banks (Practical Exams, Automated Attestation, Courses, Vacancies),
 * and Simplified User Guide & FAQ Data.
 *
 * Plain browser JS (ZERO ESM import/export) — attaches globals to window.
 */
(function (global) {
  "use strict";

  // ---------------------------------------------------------------------------
  // 1. Sudanese Universities, Technical Colleges & Vocational Institutes Catalog
  // ---------------------------------------------------------------------------
  var UNIVERSITIES = [
    {
      id: "uok",
      name_ar: "جامعة الخرطوم",
      name_en: "University of Khartoum (UofK)",
      state: "الخرطوم",
      state_en: "Khartoum",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "sust",
      name_ar: "جامعة السودان للعلوم والتكنولوجيا (SUST)",
      name_en: "Sudan University of Science and Technology (SUST)",
      state: "الخرطوم",
      state_en: "Khartoum",
      type_ar: "جامعة حكومية تقنية",
      type_en: "Public Technical University",
      accredited: true
    },
    {
      id: "oiu",
      name_ar: "جامعة أم درمان الإسلامية",
      name_en: "Omdurman Islamic University (OIU)",
      state: "الخرطوم",
      state_en: "Khartoum",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "neelain",
      name_ar: "جامعة النيلين",
      name_en: "Al-Neelain University",
      state: "الخرطوم",
      state_en: "Khartoum",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "gezira",
      name_ar: "جامعة الجزيرة — ود مدني",
      name_en: "University of Gezira (Wad Madani)",
      state: "الجزيرة",
      state_en: "Gezira",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "bahri",
      name_ar: "جامعة بحري",
      name_en: "University of Bahri",
      state: "الخرطوم",
      state_en: "Khartoum",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "karary",
      name_ar: "جامعة كرري",
      name_en: "Karary University",
      state: "الخرطوم",
      state_en: "Khartoum",
      type_ar: "جامعة حكومية هندسية",
      type_en: "Public Engineering University",
      accredited: true
    },
    {
      id: "rsu",
      name_ar: "جامعة البحر الأحمر — بورتسودان",
      name_en: "Red Sea University (Port Sudan)",
      state: "البحر الأحمر",
      state_en: "Red Sea",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "kassala",
      name_ar: "جامعة كسلا",
      name_en: "University of Kassala",
      state: "كسلا",
      state_en: "Kassala",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "kordofan",
      name_ar: "جامعة كردفان — الأبيض",
      name_en: "University of Kordofan (El-Obeid)",
      state: "شمال كردفان",
      state_en: "North Kordofan",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "bakht",
      name_ar: "جامعة بخت الرضا — الدويم",
      name_en: "University of Bakht Al-Ruda (Ed Dueim)",
      state: "النيل الأبيض",
      state_en: "White Nile",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "shendi",
      name_ar: "جامعة شندي",
      name_en: "Shendi University",
      state: "نهر النيل",
      state_en: "River Nile",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "dongola",
      name_ar: "جامعة دنقلا",
      name_en: "University of Dongola",
      state: "الشمالية",
      state_en: "Northern",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "gedaref",
      name_ar: "جامعة القضارف",
      name_en: "University of Gedaref",
      state: "القضارف",
      state_en: "Gedaref",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "nvu",
      name_ar: "جامعة وادي النيل — عطبرة",
      name_en: "Nile Valley University (Atbara)",
      state: "نهر النيل",
      state_en: "River Nile",
      type_ar: "جامعة حكومية",
      type_en: "Public University",
      accredited: true
    },
    {
      id: "tech_vtc",
      name_ar: "الكليات التقنية ومعاهد التدريب المهني (KOICA / NCTVTA)",
      name_en: "Technical Colleges & Vocational Training Institutes (KOICA / NCTVTA)",
      state: "الخرطوم",
      state_en: "Khartoum & States",
      type_ar: "معهد تقني ومهني",
      type_en: "Technical & Vocational Institute",
      accredited: true
    },
    {
      id: "other_self",
      name_ar: "أخرى / تعلم ذاتي وخبرة ميدانية",
      name_en: "Other / Self-Taught & Field Experience",
      state: "كل الولايات",
      state_en: "All States",
      type_ar: "مسار تعلم ذاتي / حرفي",
      type_en: "Self-Taught / Informal Path",
      accredited: true
    }
  ];

  // ---------------------------------------------------------------------------
  // 2. All 10 National Specializations & Domain-Specific Skills
  // ---------------------------------------------------------------------------
  var SPECIALIZATIONS = [
    {
      code: "computer_science",
      name_ar: "علوم الحاسوب وتقنية المعلومات",
      name_en: "Computer Science & IT",
      icon: "💻",
      sector_ar: "التقنية والبرمجيات",
      sector_en: "Software & Information Technology",
      skills: [
        { code: "CS-ALG", name_ar: "تطوير البرمجيات والخوارزميات (Python / JS)", name_en: "Software Development & Algorithms (Python / JS)", category: "Computer Science", category_ar: "علوم الحاسوب", category_en: "Computer Science", is_informal: false },
        { code: "CS-DB", name_ar: "تصميم قواعد البيانات ولغة SQL", name_en: "Database Design & SQL Optimization", category: "Computer Science", category_ar: "قواعد البيانات", category_en: "Databases", is_informal: false },
        { code: "CS-NET", name_ar: "شبكات الحاسوب وبروتوكولات الإنترنت", name_en: "Computer Networks & TCP/IP Protocols", category: "Networking", category_ar: "الشبكات", category_en: "Networking", is_informal: false },
        { code: "CS-SEC", name_ar: "الأمن السيبراني وحماية التطبيقات (OWASP)", name_en: "Cybersecurity & Application Security (OWASP)", category: "Security", category_ar: "الأمن السيبراني", category_en: "Cybersecurity", is_informal: false },
        { code: "CS-WEB", name_ar: "هندسة الويب وواجهات البرمجة (React / REST APIs)", name_en: "Web & API Engineering (React / REST APIs)", category: "Software Engineering", category_ar: "تطوير الويب", category_en: "Web Engineering", is_informal: false },
        { code: "CS-DATA", name_ar: "تحليل البيانات وتعلم الآلة التطبيقي", name_en: "Data Analytics & Applied Machine Learning", category: "AI & Data", category_ar: "البيانات والذكاء الاصطناعي", category_en: "AI & Data", is_informal: false }
      ]
    },
    {
      code: "electrical_engineering",
      name_ar: "الهندسة الكهربائية والإلكترونية",
      name_en: "Electrical & Electronic Engineering",
      icon: "⚡",
      sector_ar: "الكهرباء والطاقة",
      sector_en: "Electricity & Power",
      skills: [
        { code: "EE-MNT", name_ar: "الصيانة الكهربائية وتشخيص الأعطال", name_en: "Electrical Maintenance & Fault Diagnostics", category: "Electrical", category_ar: "الكهرباء والطاقة", category_en: "Electrical Power", is_informal: true },
        { code: "EE-PLC", name_ar: "برمجة لوحات التحكم الصناعي (PLC / SCADA)", name_en: "Industrial Control Panels & PLC / SCADA", category: "Automation", category_ar: "التحكم الصناعي", category_en: "Industrial Control", is_informal: false },
        { code: "EE-IEC", name_ar: "قراءة المخططات الكهربائية القياسية (IEC)", name_en: "IEC Electrical Blueprint Reading", category: "Engineering", category_ar: "الهندسة الكهربائية", category_en: "Electrical Engineering", is_informal: false },
        { code: "EE-PWR", name_ar: "شبكات توزيع القدرة والمحولات والوقاية", name_en: "Power Distribution, Transformers & Protection", category: "Power Grids", category_ar: "شبكات القدرة", category_en: "Power Grids", is_informal: false },
        { code: "EE-LOTO", name_ar: "السلامة الكهربائية وعزل مصادر الطاقة (LOTO)", name_en: "Electrical Safety & Lockout/Tagout (LOTO)", category: "Safety", category_ar: "السلامة المهنية", category_en: "Occupational Safety", is_informal: false }
      ]
    },
    {
      code: "mechanical_engineering",
      name_ar: "الهندسة الميكانيكية والصيانة",
      name_en: "Mechanical Engineering & Maintenance",
      icon: "⚙️",
      sector_ar: "الميكانيكا والصناعة",
      sector_en: "Mechanics & Manufacturing",
      skills: [
        { code: "ME-PM", name_ar: "الصيانة الوقائية والتنبؤية للآلات", name_en: "Preventive & Predictive Machinery Maintenance", category: "Mechanical", category_ar: "الصيانة الميكانيكية", category_en: "Mechanical Maintenance", is_informal: true },
        { code: "ME-HYD", name_ar: "أنظمة الهيدروليك والمضخات والضواغط", name_en: "Hydraulics, Pumps & Compressor Systems", category: "Fluid Power", category_ar: "المضخات والهيدروليك", category_en: "Hydraulics & Pumps", is_informal: false },
        { code: "ME-HVAC", name_ar: "أنظمة التكييف والتبريد الصناعي (HVAC)", name_en: "Industrial HVAC & Refrigeration Systems", category: "Thermal", category_ar: "التبريد والتكييف", category_en: "HVAC", is_informal: true },
        { code: "ME-CAD", name_ar: "الرسم الميكانيكي والتصميم بمساعدة الحاسوب (CAD)", name_en: "Mechanical Drafting & CAD Modeling", category: "Design", category_ar: "التصميم الميكانيكي", category_en: "Mechanical Design", is_informal: false },
        { code: "ME-THM", name_ar: "المحركات الحرارية والمولدات الميكانيكية", name_en: "Thermal Engines & Mechanical Generators", category: "Power Systems", category_ar: "المحركات والمولدات", category_en: "Engines & Generators", is_informal: true }
      ]
    },
    {
      code: "civil_engineering",
      name_ar: "الهندسة المدنية والمعمارية",
      name_en: "Civil & Architectural Engineering",
      icon: "🏗️",
      sector_ar: "البناء والتشييد",
      sector_en: "Construction & Infrastructure",
      skills: [
        { code: "CE-STR", name_ar: "التحليل الإنشائي وتصميم الخرسانة المسلحة", name_en: "Structural Analysis & Reinforced Concrete", category: "Structural", category_ar: "الهندسة الإنشائية", category_en: "Structural Engineering", is_informal: false },
        { code: "CE-CAD", name_ar: "الرسم الهندسي والنمذجة المعمارية (AutoCAD / BIM)", name_en: "Architectural Drafting & BIM (AutoCAD)", category: "Architecture", category_ar: "الرسم المعماري", category_en: "Architecture", is_informal: false },
        { code: "CE-SRV", name_ar: "المساحة الأرضية وأجهزة الرفع المساحي", name_en: "Land Surveying & Total Station Leveling", category: "Surveying", category_ar: "المساحة", category_en: "Surveying", is_informal: false },
        { code: "CE-BOQ", name_ar: "حساب الكميات والمواصفات وإدارة المواقع", name_en: "Quantity Surveying (BOQ) & Site Supervision", category: "Management", category_ar: "إدارة المشاريع", category_en: "Site Management", is_informal: false },
        { code: "CE-SAF", name_ar: "جودة المواد والسلامة في مواقع التشييد", name_en: "Materials Testing & Construction Site Safety", category: "Safety", category_ar: "سلامة المواقع", category_en: "Site Safety", is_informal: true }
      ]
    },
    {
      code: "accounting_finance",
      name_ar: "المحاسبة والمالية والمصارف",
      name_en: "Accounting & Finance",
      icon: "📊",
      sector_ar: "المال والمصارف",
      sector_en: "Finance & Banking",
      skills: [
        { code: "AF-IFRS", name_ar: "المحاسبة المالية وإعداد القوائم (IFRS)", name_en: "Financial Accounting & Reporting (IFRS)", category: "Accounting", category_ar: "المحاسبة المالية", category_en: "Financial Accounting", is_informal: false },
        { code: "AF-MOD", name_ar: "النمذجة المالية وتحليل البيانات (Excel / BI)", name_en: "Financial Modeling & Spreadsheet Analytics", category: "Finance", category_ar: "التحليل المالي", category_en: "Financial Analysis", is_informal: false },
        { code: "AF-BNK", name_ar: "العمليات المصرفية والامتثال وإدارة المخاطر", name_en: "Banking Operations, Compliance & Risk Control", category: "Banking", category_ar: "المصارف والمخاطر", category_en: "Banking & Risk", is_informal: false },
        { code: "AF-AUD", name_ar: "المراجعة الداخلية والتدقيق الضريبي", name_en: "Internal Auditing & Tax Compliance", category: "Auditing", category_ar: "التدقيق والمراجعة", category_en: "Auditing", is_informal: false },
        { code: "AF-ERP", name_ar: "أنظمة تخطيط الموارد المالية (ERP)", name_en: "Enterprise Financial ERP Systems", category: "Systems", category_ar: "النظم المحاسبية", category_en: "Accounting Systems", is_informal: false }
      ]
    },
    {
      code: "business_admin",
      name_ar: "إدارة الأعمال والموارد البشرية",
      name_en: "Business Administration & HR",
      icon: "💼",
      sector_ar: "الإدارة والأعمال",
      sector_en: "Business & Management",
      skills: [
        { code: "BA-PM", name_ar: "إدارة المشاريع والتخطيط الاستراتيجي", name_en: "Project Management & Strategic Planning", category: "Management", category_ar: "إدارة المشاريع", category_en: "Project Management", is_informal: false },
        { code: "BA-HR", name_ar: "إدارة الموارد البشرية واستقطاب الكفاءات", name_en: "Human Resources & Talent Acquisition", category: "HR", category_ar: "الموارد البشرية", category_en: "Human Resources", is_informal: false },
        { code: "BA-SCM", name_ar: "إدارة سلاسل الإمداد والمشتريات اللوجستية", name_en: "Supply Chain & Logistics Procurement", category: "Logistics", category_ar: "سلاسل الإمداد", category_en: "Supply Chain", is_informal: false },
        { code: "BA-KPI", name_ar: "تحليل مؤشرات الأداء والتقارير التنفيذية", name_en: "Business KPIs & Executive Reporting", category: "Analytics", category_ar: "ذكاء الأعمال", category_en: "Business Intelligence", is_informal: false },
        { code: "BA-SME", name_ar: "ريادة الأعمال وإدارة المنشآت الصغيرة", name_en: "Entrepreneurship & SME Operations", category: "Operations", category_ar: "ريادة الأعمال", category_en: "Entrepreneurship", is_informal: true }
      ]
    },
    {
      code: "nursing_health",
      name_ar: "التمريض والعلوم الصحية",
      name_en: "Nursing & Health Sciences",
      icon: "🩺",
      sector_ar: "الصحة والرعاية الطبية",
      sector_en: "Healthcare & Medical Services",
      skills: [
        { code: "NH-CLIN", name_ar: "الرعاية التمريضية السريرية ومتابعة العلامات الحيوية", name_en: "Clinical Nursing & Vital Signs Monitoring", category: "Clinical", category_ar: "التمريض السريري", category_en: "Clinical Care", is_informal: false },
        { code: "NH-EMR", name_ar: "الفرز الإسعافي وإدارة الطوارئ الطبية", name_en: "Emergency Triage & First Aid Response", category: "Emergency", category_ar: "الطوارئ والإسعاف", category_en: "Emergency Care", is_informal: false },
        { code: "NH-INF", name_ar: "مكافحة العدوى والسلامة الحيوية والتعقيم", name_en: "Infection Control, Sterilization & Biosafety", category: "Safety", category_ar: "مكافحة العدوى", category_en: "Infection Control", is_informal: false },
        { code: "NH-REC", name_ar: "إدارة السجلات الطبية الرقمية والإحصاء الصحي", name_en: "Digital Medical Records & Health Informatics", category: "Health IT", category_ar: "المعلوماتية الصحية", category_en: "Health Informatics", is_informal: false },
        { code: "NH-PUB", name_ar: "صحة المجتمع والتوعية الوبائية الميدانية", name_en: "Community Health & Field Epidemiology", category: "Public Health", category_ar: "الصحة العامة", category_en: "Public Health", is_informal: false }
      ]
    },
    {
      code: "agriculture_food",
      name_ar: "الهندسة الزراعية وتقنية الغذاء",
      name_en: "Agricultural Engineering & Food Tech",
      icon: "🌾",
      sector_ar: "الزراعة والأمن الغذائي",
      sector_en: "Agriculture & Food Security",
      skills: [
        { code: "AG-IRR", name_ar: "تصميم وتشغيل شبكات الري الحديث والمحوري", name_en: "Modern Drip & Pivot Irrigation Engineering", category: "Irrigation", category_ar: "نظم الري", category_en: "Irrigation Systems", is_informal: false },
        { code: "AG-CRP", name_ar: "إدارة المحاصيل وخصوبة التربة والزراعة الذكية", name_en: "Crop Production, Soil Health & Climate-Smart Farming", category: "Agronomy", category_ar: "الإنتاج الزراعي", category_en: "Agronomy", is_informal: true },
        { code: "AG-FQC", name_ar: "سلامة وتصنيع الأغذية ونظام الهاسب (HACCP)", name_en: "Food Processing Safety & HACCP Quality Control", category: "Food Tech", category_ar: "تقنية الغذاء", category_en: "Food Technology", is_informal: false },
        { code: "AG-MCH", name_ar: "تشغيل وصيانة الآليات والمعدات الزراعية", name_en: "Agricultural Machinery Operation & Maintenance", category: "Machinery", category_ar: "الميكنة الزراعية", category_en: "Agri Machinery", is_informal: true },
        { code: "AG-CLD", name_ar: "سلاسل التبريد وتقليل الفاقد بعد الحصاد", name_en: "Cold Chains & Post-Harvest Loss Reduction", category: "Supply Chain", category_ar: "ما بعد الحصاد", category_en: "Post-Harvest", is_informal: false }
      ]
    },
    {
      code: "solar_renewable",
      name_ar: "الطاقة الشمسية والمتجددة",
      name_en: "Solar & Renewable Energy",
      icon: "☀️",
      sector_ar: "الطاقة المتجددة",
      sector_en: "Renewable & Solar Energy",
      skills: [
        { code: "SR-PV", name_ar: "حساب الأحمال وتصميم منظومات الألواح الشمسية (PV)", name_en: "Load Sizing & Solar PV Array Design", category: "Solar Design", category_ar: "التصميم الشمسي", category_en: "Solar PV Design", is_informal: false },
        { code: "SR-INV", name_ar: "تركيب وبرمجة الإنفرترات الهجينة ومنظمات MPPT", name_en: "Hybrid Inverter & MPPT Controller Setup", category: "Inverters", category_ar: "الإنفرترات والتحكم", category_en: "Inverters & MPPT", is_informal: true },
        { code: "SR-BAT", name_ar: "أنظمة تخزين البطاريات وإدارة الطاقة (BMS)", name_en: "Battery Storage Banks & BMS Maintenance", category: "Storage", category_ar: "تخزين الطاقة", category_en: "Energy Storage", is_informal: true },
        { code: "SR-PMP", name_ar: "منظومات ضخ المياه بالطاقة الشمسية للري", name_en: "Solar-Powered Water Pumping Systems", category: "Solar Pumping", category_ar: "الري الشمسي", category_en: "Solar Pumping", is_informal: true },
        { code: "SR-GRD", name_ar: "الحماية من الصواعق والتأريض وسلامة التيار المستمر", name_en: "DC Protection, Earthing & Lightning Arrestors", category: "Safety", category_ar: "سلامة الطاقة الشمسية", category_en: "Solar Safety", is_informal: false }
      ]
    },
    {
      code: "vocational_crafts",
      name_ar: "الحرف المهنية والتقنية التطبيقية",
      name_en: "Vocational Skilled Crafts",
      icon: "🔧",
      sector_ar: "الصناعة والحرف",
      sector_en: "Industry & Skilled Crafts",
      skills: [
        { code: "VC-PLM", name_ar: "السباكة والتمديدات الحرارية واختبار الشبكات (PPR)", name_en: "Plumbing, PPR Piping & Hydrostatic Testing", category: "Plumbing", category_ar: "السباكة والتمديدات", category_en: "Plumbing & Piping", is_informal: true },
        { code: "VC-WLD", name_ar: "اللحام القوسي وتشكيل الهياكل المعدنية", name_en: "Arc/TIG Welding & Metal Fabrication", category: "Welding", category_ar: "اللحام والمعادن", category_en: "Welding & Metalwork", is_informal: true },
        { code: "VC-AUT", name_ar: "تشخيص أعطال المركبات والميكانيكا الخفيفة", name_en: "Automotive Diagnostics & Light Vehicle Repair", category: "Automotive", category_ar: "صيانة المركبات", category_en: "Automotive Repair", is_informal: true },
        { code: "VC-WIR", name_ar: "التمديدات الكهربائية المنزلية ولوحات القواطع", name_en: "Building Electrical Wiring & Breaker Boards", category: "Craft Electrical", category_ar: "التمديدات المنزلية", category_en: "Building Wiring", is_informal: true },
        { code: "VC-CRP", name_ar: "النجارة المعمارية وتفصيل الألمنيوم", name_en: "Architectural Carpentry & Aluminum Fabrication", category: "Carpentry", category_ar: "النجارة والألمنيوم", category_en: "Carpentry & Aluminum", is_informal: true }
      ]
    }
  ];

  // ---------------------------------------------------------------------------
  // 3. Complete Domain Banks for ALL 10 Specializations (Strict Isolation)
  //    Each specialization has: practical (5 Qs), attestation (5 Qs), courses, jobs
  // ---------------------------------------------------------------------------
  var DOMAIN_BANKS = {
    computer_science: {
      practical: {
        id: "prac-cs-1",
        specialization: "computer_science",
        title_ar: "التقييم العملي الشامل: هندسة البرمجيات وقواعد البيانات والأمن السيبراني",
        title_en: "Practical Competency Exam: Software Engineering, Databases & Cybersecurity",
        description_ar: "يقيس كفاءتك العملية في الخوارزميات، تحسين قواعد البيانات SQL، الشبكات، أمن تطبيقات الويب، وبناء واجهات البرمجة.",
        description_en: "Evaluates hands-on proficiency in algorithms, SQL query optimization, networking, OWASP application security, and REST APIs.",
        duration_min: 10,
        pass_mark: 60,
        questions: [
          {
            id: "cs-p1",
            prompt_ar: "ما التعقيد الزمني (Time Complexity) لخوارزمية البحث الثنائي (Binary Search) في مصفوفة مرتبة طولها n؟",
            prompt_en: "What is the worst-case time complexity of Binary Search on a sorted array of length n?",
            options_ar: ["O(n)", "O(log n)", "O(n log n)", "O(1)"],
            options_en: ["O(n)", "O(log n)", "O(n log n)", "O(1)"],
            correct_index: 1
          },
          {
            id: "cs-p2",
            prompt_ar: "أي عبارة SQL تُرجع فقط الصفوف المتطابقة في كلا الجدولين عند الربط؟",
            prompt_en: "Which SQL JOIN returns only the rows that have matching values in both tables?",
            options_ar: ["LEFT OUTER JOIN", "CROSS JOIN", "INNER JOIN", "FULL OUTER JOIN"],
            options_en: ["LEFT OUTER JOIN", "CROSS JOIN", "INNER JOIN", "FULL OUTER JOIN"],
            correct_index: 2
          },
          {
            id: "cs-p3",
            prompt_ar: "ما الإجراء الأمني الفعّال لمنع ثغرة حقن قواعد البيانات (SQL Injection) في واجهات الخادم؟",
            prompt_en: "Which defense reliably prevents SQL Injection vulnerabilities in backend queries?",
            options_ar: [
              "استخدام الاستعلامات المعاملية (Parameterized Queries / Prepared Statements)",
              "إخفاء رسائل الخطأ في المتصفح فقط",
              "تشفير اسم الجدول بترميز Base64",
              "حذف مسافات النص من جهة العميل (Frontend) فقط"
            ],
            options_en: [
              "Using Parameterized Queries / Prepared Statements",
              "Hiding browser error alerts only",
              "Base64-encoding SQL table names",
              "Trimming spaces on the frontend only"
            ],
            correct_index: 0
          },
          {
            id: "cs-p4",
            prompt_ar: "في بروتوكول RESTful API عبر HTTP، ما رمز الحالة الأنسب عند إنشاء مورد جديد بنجاح؟",
            prompt_en: "In a RESTful HTTP API, which status code best indicates that a new resource was successfully created?",
            options_ar: ["200 OK", "201 Created", "204 No Content", "304 Not Modified"],
            options_en: ["200 OK", "201 Created", "204 No Content", "304 Not Modified"],
            correct_index: 1
          },
          {
            id: "cs-p5",
            prompt_ar: "عند انقطاع الاتصال بخادم ويب مع استمرار استجابة عنوان IP، ما الخدمة التي يُرجّح تعطلها أو خطأ إعدادها؟",
            prompt_en: "If a server responds to its IP address via ping but fails to resolve by domain name, which service is likely failing?",
            options_ar: ["DHCP", "DNS", "ARP", "SMTP"],
            options_en: ["DHCP", "DNS", "ARP", "SMTP"],
            correct_index: 1
          }
        ]
      },
      attestation: {
        id: "att-cs-1",
        specialization: "computer_science",
        badge_ar: "تزكية آلية — علوم الحاسوب وتقنية المعلومات",
        badge_en: "Automated Attestation — Computer Science & IT",
        title_ar: "اختبار التزكية الآلية لمهارات البرمجة والنظم والشبكات",
        title_en: "Automated Attestation Exam for Software, Systems & Networking",
        description_ar: "تقييم موضوعي معياري لتوثيق مهارات علوم الحاسوب وإصدار شارة كفاءة رقمية موثّقة.",
        description_en: "Objective rubric-based assessment to certify Computer Science competencies and issue a verified digital badge.",
        duration_min: 8,
        pass_mark: 60,
        questions: [
          {
            id: "cs-a1",
            prompt_ar: "لماذا تُخزّن كلمات المرور في قواعد البيانات باستخدام خوارزميات مثل Argon2 أو bcrypt بدلاً من SHA-256 السريع؟",
            prompt_en: "Why should passwords be hashed with Argon2 or bcrypt rather than plain fast SHA-256?",
            options_ar: [
              "لأنها خوارزميات قابلة لفك التشفير عند الحاجة",
              "لأنها بطيئة حسابياً وتقاوم هجمات التخمين والبطاقات الرسومية مع إضافة Salt تلقائي",
              "لأنها تضغط حجم قاعدة البيانات بمقدار النصف",
              "لأنها تعمل فقط في المتصفح دون خادم"
            ],
            options_en: [
              "Because they are reversible when needed",
              "Because they are memory/time-hard with built-in salting to resist GPU brute-force attacks",
              "Because they compress database storage by half",
              "Because they run exclusively in the browser"
            ],
            correct_index: 1
          },
          {
            id: "cs-a2",
            prompt_ar: "ما وظيفة الفهرس (Index) في جداول قواعد البيانات العلائقية؟",
            prompt_en: "What is the primary purpose of an Index on a relational database table?",
            options_ar: [
              "تسريع عمليات البحث والاستعلام (SELECT) على الأعمدة المفهرسة",
              "منع المستخدمين من حذف الجداول",
              "تشفير محتويات العمود تلقائياً",
              "تحويل قاعدة البيانات إلى صيغة CSV"
            ],
            options_en: [
              "Speeding up SELECT lookups and filtering on indexed columns",
              "Preventing users from dropping tables",
              "Automatically encrypting column contents",
              "Exporting the database to CSV format"
            ],
            correct_index: 0
          },
          {
            id: "cs-a3",
            prompt_ar: "في نظام Git، ما الأمر الذي يُنشئ فرعاً جديداً (Branch) وينتقل إليه مباشرة؟",
            prompt_en: "In Git, which command creates a new branch and immediately switches to it?",
            options_ar: ["git merge feature", "git checkout -b feature", "git rebase main", "git status -b"],
            options_en: ["git merge feature", "git checkout -b feature", "git rebase main", "git status -b"],
            correct_index: 1
          },
          {
            id: "cs-a4",
            prompt_ar: "أي بنية بيانات تضمن مبدأ «الداخل أولاً يخرج أولاً» (FIFO) لإدارة المهام المتزامنة؟",
            prompt_en: "Which data structure enforces First-In, First-Out (FIFO) ordering for task scheduling?",
            options_ar: ["Stack (المكدس)", "Queue (الطابور)", "Binary Heap", "Hash Table"],
            options_en: ["Stack", "Queue", "Binary Heap", "Hash Table"],
            correct_index: 1
          },
          {
            id: "cs-a5",
            prompt_ar: "ما الغرض من تفعيل HTTPS/TLS بين المتصفح وخادم التطبيق؟",
            prompt_en: "What does HTTPS/TLS provide between a web browser and an application server?",
            options_ar: [
              "زيادة سرعة القرص الصلب في الخادم",
              "تشفير البيانات أثناء النقل والتحقق من هوية الخادم ومنع التنصت والتعديل",
              "إلغاء الحاجة إلى جدار حماية أو مصادقة المستخدمين",
              "تخزين البيانات محلياً في IndexedDB"
            ],
            options_en: [
              "Increasing server hard-drive speed",
              "Transport encryption, server identity authentication, and integrity against tampering",
              "Removing the need for user authentication",
              "Persisting local state in IndexedDB"
            ],
            correct_index: 1
          }
        ]
      },
      courses: [
        {
          id: "crs-cs-1",
          specialization: "computer_science",
          title_ar: "معسكر هندسة البرمجيات المتكامل (Python, Django & React)",
          title_en: "Full-Stack Software Engineering Bootcamp (Python, Django & React)",
          provider_ar: "جامعة الخرطوم — مركز الحاسب الآلي",
          provider_en: "University of Khartoum — Computer Center",
          duration_ar: "4 أسابيع (60 ساعة تطبيقية)",
          duration_en: "4 Weeks (60 Applied Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "هندسة الويب وواجهات البرمجة (React / REST APIs)",
          skill_en: "Web & API Engineering (React / REST APIs)",
          target_level: 4
        },
        {
          id: "crs-cs-2",
          specialization: "computer_science",
          title_ar: "تصميم قواعد البيانات وتحسين الاستعلامات (PostgreSQL & SQL)",
          title_en: "Database Architecture & SQL Optimization (PostgreSQL)",
          provider_ar: "جامعة السودان للعلوم والتكنولوجيا (SUST)",
          provider_en: "Sudan University of Science and Technology (SUST)",
          duration_ar: "3 أسابيع (36 ساعة)",
          duration_en: "3 Weeks (36 Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "تصميم قواعد البيانات ولغة SQL",
          skill_en: "Database Design & SQL Optimization",
          target_level: 4
        },
        {
          id: "crs-cs-3",
          specialization: "computer_science",
          title_ar: "الأمن السيبراني واختبار اختراق تطبيقات الويب (OWASP)",
          title_en: "Cybersecurity & Web Application Hardening (OWASP)",
          provider_ar: "جامعة النيلين — كلية علوم الحاسوب",
          provider_en: "Al-Neelain University — Faculty of Computer Science",
          duration_ar: "أسبوعان (30 ساعة)",
          duration_en: "2 Weeks (30 Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "الأمن السيبراني وحماية التطبيقات (OWASP)",
          skill_en: "Cybersecurity & Application Security (OWASP)",
          target_level: 4
        }
      ],
      jobs: [
        {
          id: "vac-cs-1",
          specialization: "computer_science",
          title_ar: "مهندس برمجيات وتطوير تطبيقات الويب (Full-Stack)",
          title_en: "Full-Stack Software & Web Applications Engineer",
          org_ar: "شركة النيلين للحلول البرمجية والتحول الرقمي",
          org_en: "Al-Neelain Software Solutions & Digital Transformation Co.",
          sector_ar: "التقنية والبرمجيات",
          sector_en: "Software & Information Technology",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          required_skills: [
            { code: "CS-ALG", name_ar: "تطوير البرمجيات والخوارزميات (Python / JS)", name_en: "Software Development & Algorithms (Python / JS)", req_level: 4, weight: 0.40, is_mandatory: true, is_informal: false },
            { code: "CS-DB", name_ar: "تصميم قواعد البيانات ولغة SQL", name_en: "Database Design & SQL Optimization", req_level: 4, weight: 0.35, is_mandatory: true, is_informal: false },
            { code: "CS-SEC", name_ar: "الأمن السيبراني وحماية التطبيقات (OWASP)", name_en: "Cybersecurity & Application Security (OWASP)", req_level: 3, weight: 0.25, is_mandatory: false, is_informal: false }
          ]
        },
        {
          id: "vac-cs-2",
          specialization: "computer_science",
          title_ar: "أخصائي شبكات وأمن سيبراني وبنية تحتية",
          title_en: "Network Security & Cloud Infrastructure Specialist",
          org_ar: "مركز التحول الرقمي والاتصالات — بورتسودان",
          org_en: "Digital Transformation & Telecom Center — Port Sudan",
          sector_ar: "التقنية والبرمجيات",
          sector_en: "Software & Information Technology",
          state_ar: "البحر الأحمر",
          state_en: "Red Sea",
          required_skills: [
            { code: "CS-NET", name_ar: "شبكات الحاسوب وبروتوكولات الإنترنت", name_en: "Computer Networks & TCP/IP Protocols", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: false },
            { code: "CS-SEC", name_ar: "الأمن السيبراني وحماية التطبيقات (OWASP)", name_en: "Cybersecurity & Application Security (OWASP)", req_level: 4, weight: 0.35, is_mandatory: true, is_informal: false },
            { code: "CS-DB", name_ar: "تصميم قواعد البيانات ولغة SQL", name_en: "Database Design & SQL Optimization", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        },
        {
          id: "vac-cs-3",
          specialization: "computer_science",
          title_ar: "مطور ذكاء اصطناعي وتحليل بيانات (Python / ML)",
          title_en: "Applied Machine Learning & Data Engineer",
          org_ar: "مختبر البيانات الوطني للخدمات الرقمية",
          org_en: "National Data & Digital Services Lab",
          sector_ar: "التقنية والبرمجيات",
          sector_en: "Software & Information Technology",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          required_skills: [
            { code: "CS-DATA", name_ar: "تحليل البيانات وتعلم الآلة التطبيقي", name_en: "Data Analytics & Applied Machine Learning", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: false },
            { code: "CS-ALG", name_ar: "تطوير البرمجيات والخوارزميات (Python / JS)", name_en: "Software Development & Algorithms (Python / JS)", req_level: 4, weight: 0.35, is_mandatory: true, is_informal: false },
            { code: "CS-WEB", name_ar: "هندسة الويب وواجهات البرمجة (React / REST APIs)", name_en: "Web & API Engineering (React / REST APIs)", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        }
      ]
    },

    electrical_engineering: {
      practical: {
        id: "prac-ee-1",
        specialization: "electrical_engineering",
        title_ar: "التقييم العملي: صيانة لوحات التوزيع والتحكم الصناعي والسلامة الكهربائية",
        title_en: "Practical Competency Exam: Distribution Panels, PLC Control & Electrical Safety",
        description_ar: "اختبار معياري في إجراءات العزل الآمن LOTO، رموز مخططات IEC، محركات 3-Phase، ووقاية دوائر القدرة.",
        description_en: "Standardized exam covering LOTO isolation, IEC schematic symbols, 3-phase motors, and power circuit protection.",
        duration_min: 10,
        pass_mark: 60,
        questions: [
          {
            id: "ee-p1",
            prompt_ar: "قبل المباشرة بصيانة لوحة توزيع جهد 380 فولت، ما الإجراء الهندسي الإلزامي الأول؟",
            prompt_en: "Before servicing a 380V distribution panel, what is the mandatory first engineering step?",
            options_ar: [
              "ارتداء القفازات فقط مع بقاء القاطع مغلقاً",
              "فصل القاطع الرئيسي وتطبيق قفل العزل (LOTO) وفحص غياب الجهد بجهاز معاير",
              "رفع جهد الاختبار للتأكد من استقرار التيار",
              "فصل خط التعادل (Neutral) أولاً أثناء وجود الحمل"
            ],
            options_en: [
              "Wearing gloves only while keeping the breaker energized",
              "Disconnecting the main breaker, applying Lockout/Tagout (LOTO) & verifying zero voltage",
              "Increasing test voltage to stabilize load",
              "Disconnecting the Neutral line first under live load"
            ],
            correct_index: 1
          },
          {
            id: "ee-p2",
            prompt_ar: "في مخططات الدوائر الكهربائية القياسية IEC، ماذا يمثل الرمز (QF)؟",
            prompt_en: "In standard IEC electrical schematics, what does the symbol (QF) represent?",
            options_ar: [
              "محول قياس تيار",
              "قاطع حماية آلي للدائرة (Circuit Breaker)",
              "مقاومة حرارية متغيرة",
              "مكثف تحسين معامل القدرة"
            ],
            options_en: [
              "Current measurement transformer",
              "Automatic Circuit Protection Breaker",
              "Variable thermal resistor",
              "Power factor correction capacitor"
            ],
            correct_index: 1
          },
          {
            id: "ee-p3",
            prompt_ar: "ما وظيفة مرحل زيادة التيار الحراري (Thermal Overload Relay) في دائرة تشغيل محرك ثلاثي الطور؟",
            prompt_en: "What is the primary function of a Thermal Overload Relay in a 3-phase motor starter?",
            options_ar: [
              "حماية المحرك من السحب الزائد للتيار لفترات طويلة وارتفاع الحرارة",
              "تحويل التيار المستمر إلى تيار متردد",
              "تخفيض جهد الشبكة من 380V إلى 12V",
              "عكس اتجاه دوران المحرك تلقائياً"
            ],
            options_en: [
              "Protecting the motor from sustained overcurrent and overheating",
              "Converting DC power to AC power",
              "Stepping down voltage from 380V to 12V",
              "Automatically reversing motor shaft rotation"
            ],
            correct_index: 0
          },
          {
            id: "ee-p4",
            prompt_ar: "في أنظمة التأريض الوقائي، ما الفائدة المباشرة لقاطع التسرب الأرضي (RCD / ELCB)؟",
            prompt_en: "In protective earthing systems, what is the direct role of an RCD / ELCB?",
            options_ar: [
              "فصل الدائرة خلال أجزاء من الثانية عند تسرب تيار إلى الأرض لحماية الأشخاص من الصعق",
              "رفع معامل القدرة في المحولات",
              "منع تقلبات التردد في المولدات",
              "تنظيم سرعة مراوح التبريد"
            ],
            options_en: [
              "Tripping the circuit within milliseconds upon earth leakage to prevent electrocution",
              "Boosting power factor in transformers",
              "Preventing frequency drift in generators",
              "Regulating cooling fan speed"
            ],
            correct_index: 0
          },
          {
            id: "ee-p5",
            prompt_ar: "كيف يتم عكس اتجاه دوران محرك حثي ثلاثي الطور (3-Phase Induction Motor)؟",
            prompt_en: "How is the rotation direction of a 3-phase induction motor reversed?",
            options_ar: [
              "بتبديل أي طورين (Phase) من أطوار التغذية الثلاثة",
              "بتغيير سلك التأريض فقط",
              "بزيادة تردد التغذية إلى الضعف",
              "بفصل سلك التعادل (Neutral)"
            ],
            options_en: [
              "Swapping any two of the three supply phases",
              "Changing the earthing wire only",
              "Doubling the supply frequency",
              "Disconnecting the Neutral conductor"
            ],
            correct_index: 0
          }
        ]
      },
      attestation: {
        id: "att-ee-1",
        specialization: "electrical_engineering",
        badge_ar: "تزكية آلية — الهندسة الكهربائية والإلكترونية",
        badge_en: "Automated Attestation — Electrical & Electronic Engineering",
        title_ar: "اختبار التزكية الآلية للهندسة الكهربائية والتحكم",
        title_en: "Automated Attestation Exam for Electrical & Control Systems",
        description_ar: "تقييم موضوعي لتوثيق كفاءات الصيانة الكهربائية، PLC، والوقاية في شبكات التوزيع.",
        description_en: "Objective verification of electrical maintenance, PLC automation, and distribution protection skills.",
        duration_min: 8,
        pass_mark: 60,
        questions: [
          {
            id: "ee-a1",
            prompt_ar: "ما الجهاز المستخدم لقياس مقاومة العزل بين ملفات المحرك وجسمه المعدني بالكيلوفولت؟",
            prompt_en: "Which instrument measures insulation resistance between motor windings and the frame at high DC test voltage?",
            options_ar: ["جهاز الميجر (Megohmmeter / Megger)", "الأوسيلوسكوب", "الأميتر الحراري", "جهاز التاكيوميتر"],
            options_en: ["Megohmmeter (Megger)", "Oscilloscope", "Thermal Ammeter", "Tachometer"],
            correct_index: 0
          },
          {
            id: "ee-a2",
            prompt_ar: "في وحدات التحكم المنطقي القابلة للبرمجة (PLC)، ما وظيفة وحدة الإدخال الرقمية (Digital Input)؟",
            prompt_en: "In a PLC system, what is the role of a Digital Input module?",
            options_ar: [
              "استقبال إشارات الحالة الثنائية (تشغيل/إيقاف) من المفاتيح والحساسات",
              "توليد جهد 11 كيلوفولت للمحولات",
              "تشغيل المحركات مباشرة بدون كونتاكتور",
              "تبريد خزانة الكهرباء"
            ],
            options_en: [
              "Reading binary ON/OFF signals from switches and field sensors",
              "Generating 11kV voltage for transformers",
              "Driving heavy motors directly without contactors",
              "Cooling the electrical cabinet"
            ],
            correct_index: 0
          },
          {
            id: "ee-a3",
            prompt_ar: "لماذا تُستخدم مكثفات تحسين معامل القدرة (Power Factor Correction) في المصانع؟",
            prompt_en: "Why are Power Factor Correction capacitor banks installed in industrial plants?",
            options_ar: [
              "لتقليل القدرة غير الفعالة (kVAR) وخفض التيار المسحوب والفواقد في الكابلات",
              "لزيادة التردد من 50Hz إلى 100Hz",
              "لإلغاء الحاجة لقواطع الحماية",
              "لتخزين الطاقة الكهربائية لأيام طويلة"
            ],
            options_en: [
              "To reduce reactive power (kVAR), lower line current, and minimize cable losses",
              "To increase grid frequency from 50Hz to 100Hz",
              "To eliminate protective circuit breakers",
              "To store electricity for multiple days"
            ],
            correct_index: 0
          },
          {
            id: "ee-a4",
            prompt_ar: "ما خطورة فتح الدائرة الثانوية لمحول التيار (CT Secondary) أثناء مرور تيار في الدائرة الابتدائية؟",
            prompt_en: "What is the hazard of opening a Current Transformer (CT) secondary circuit while primary current flows?",
            options_ar: [
              "تولّد جهد عالٍ جداً خطر على الأفراد وتلف عزل المحول",
              "تحسّن كفاءة المحول تلقائياً",
              "انخفاض درجة حرارة اللوحة إلى الصفر",
              "توقف عداد الطاقة عن القراءة فقط دون مخاطر"
            ],
            options_en: [
              "Dangerously high secondary voltage buildup risking electrocution and insulation breakdown",
              "Automatic improvement in transformer efficiency",
              "Panel temperature drops to zero",
              "Harmless pause in metering only"
            ],
            correct_index: 0
          },
          {
            id: "ee-a5",
            prompt_ar: "في دوائر التحكم الكهربائي، ما الفرق بين نقاط التلامس NO و NC؟",
            prompt_en: "In control wiring, what is the difference between NO and NC contacts?",
            options_ar: [
              "NO مفتوحة طبيعياً وتُغلق عند التفعيل، بينما NC مغلقة طبيعياً وتُفتح عند التفعيل",
              "NO للجهد العالي و NC للجهد المنخفض فقط",
              "كلاهما متصلان باستمرار بالأرضي",
              "NO تستخدم للتيار المستمر فقط"
            ],
            options_en: [
              "NO is Normally Open and closes when actuated; NC is Normally Closed and opens when actuated",
              "NO is for high voltage and NC is for low voltage only",
              "Both are permanently bonded to earth",
              "NO is exclusively for DC circuits"
            ],
            correct_index: 0
          }
        ]
      },
      courses: [
        {
          id: "crs-ee-1",
          specialization: "electrical_engineering",
          title_ar: "دورة صيانة لوحات التوزيع والتحكم الصناعي (PLC)",
          title_en: "Distribution Panels & Industrial Control (PLC) Maintenance",
          provider_ar: "مركز التدريب المهني السوداني الكوري — الخرطوم (KOICA VTC)",
          provider_en: "Sudanese-Korean Vocational Training Center — Khartoum (KOICA VTC)",
          duration_ar: "أسبوعان (40 ساعة عملية)",
          duration_en: "2 Weeks (40 Practical Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "برمجة لوحات التحكم الصناعي (PLC / SCADA)",
          skill_en: "Industrial Control Panels & PLC / SCADA",
          target_level: 4
        },
        {
          id: "crs-ee-2",
          specialization: "electrical_engineering",
          title_ar: "دورة قراءة المخططات الكهربائية والرموز الهندسية IEC",
          title_en: "IEC Electrical Blueprint Reading & Engineering Symbols",
          provider_ar: "جامعة السودان للعلوم والتكنولوجيا (SUST)",
          provider_en: "Sudan University of Science and Technology (SUST)",
          duration_ar: "12 ساعة تدريبية",
          duration_en: "12 Training Hours",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "قراءة المخططات الكهربائية القياسية (IEC)",
          skill_en: "IEC Electrical Blueprint Reading",
          target_level: 3
        },
        {
          id: "crs-ee-3",
          specialization: "electrical_engineering",
          title_ar: "دورة السلامة المهنية وعزل مصادر الطاقة (OSHA / LOTO)",
          title_en: "Electrical Safety & Energy Isolation (OSHA / LOTO)",
          provider_ar: "المجلس القومي للتدريب المهني والتلمذة الصناعية (NCTVTA)",
          provider_en: "National Council for Vocational Training (NCTVTA)",
          duration_ar: "6 ساعات مكثفة",
          duration_en: "6 Intensive Hours",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "السلامة الكهربائية وعزل مصادر الطاقة (LOTO)",
          skill_en: "Electrical Safety & Lockout/Tagout (LOTO)",
          target_level: 3
        }
      ],
      jobs: [
        {
          id: "vac-ee-1",
          specialization: "electrical_engineering",
          title_ar: "مهندس / فني صيانة كهربائية ولوحات تحكم صناعي",
          title_en: "Electrical Maintenance & Industrial Control Panels Engineer",
          org_ar: "شركة الخدمات المتكاملة والإنشاءات — الخرطوم",
          org_en: "Integrated Services & Construction Co. — Khartoum",
          sector_ar: "الكهرباء والطاقة",
          sector_en: "Electricity & Power",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          required_skills: [
            { code: "EE-MNT", name_ar: "الصيانة الكهربائية وتشخيص الأعطال", name_en: "Electrical Maintenance & Fault Diagnostics", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: true },
            { code: "EE-IEC", name_ar: "قراءة المخططات الكهربائية القياسية (IEC)", name_en: "IEC Electrical Blueprint Reading", req_level: 3, weight: 0.30, is_mandatory: true, is_informal: false },
            { code: "EE-LOTO", name_ar: "السلامة الكهربائية وعزل مصادر الطاقة (LOTO)", name_en: "Electrical Safety & Lockout/Tagout (LOTO)", req_level: 3, weight: 0.25, is_mandatory: true, is_informal: false }
          ]
        },
        {
          id: "vac-ee-2",
          specialization: "electrical_engineering",
          title_ar: "مهندس وقاية ومحطات توزيع قدرة كهربائية",
          title_en: "Power Distribution & Substation Protection Engineer",
          org_ar: "الشركة السودانية لتوزيع الكهرباء",
          org_en: "Sudanese Electricity Distribution Company",
          sector_ar: "الكهرباء والطاقة",
          sector_en: "Electricity & Power",
          state_ar: "نهر النيل",
          state_en: "River Nile",
          required_skills: [
            { code: "EE-PWR", name_ar: "شبكات توزيع القدرة والمحولات والوقاية", name_en: "Power Distribution, Transformers & Protection", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: false },
            { code: "EE-PLC", name_ar: "برمجة لوحات التحكم الصناعي (PLC / SCADA)", name_en: "Industrial Control Panels & PLC / SCADA", req_level: 3, weight: 0.35, is_mandatory: false, is_informal: false },
            { code: "EE-LOTO", name_ar: "السلامة الكهربائية وعزل مصادر الطاقة (LOTO)", name_en: "Electrical Safety & Lockout/Tagout (LOTO)", req_level: 3, weight: 0.20, is_mandatory: true, is_informal: false }
          ]
        },
        {
          id: "vac-ee-3",
          specialization: "electrical_engineering",
          title_ar: "فني أتمتة وتحكم آلي لمصانع الأغذية",
          title_en: "PLC Automation & Control Technician",
          org_ar: "مجموعة مصانع الجزيرة الصناعية",
          org_en: "Gezira Industrial Manufacturing Group",
          sector_ar: "الكهرباء والطاقة",
          sector_en: "Electricity & Power",
          state_ar: "الجزيرة",
          state_en: "Gezira",
          required_skills: [
            { code: "EE-PLC", name_ar: "برمجة لوحات التحكم الصناعي (PLC / SCADA)", name_en: "Industrial Control Panels & PLC / SCADA", req_level: 4, weight: 0.50, is_mandatory: true, is_informal: false },
            { code: "EE-MNT", name_ar: "الصيانة الكهربائية وتشخيص الأعطال", name_en: "Electrical Maintenance & Fault Diagnostics", req_level: 3, weight: 0.30, is_mandatory: true, is_informal: true },
            { code: "EE-IEC", name_ar: "قراءة المخططات الكهربائية القياسية (IEC)", name_en: "IEC Electrical Blueprint Reading", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        }
      ]
    },

    mechanical_engineering: {
      practical: {
        id: "prac-me-1",
        specialization: "mechanical_engineering",
        title_ar: "التقييم العملي: الصيانة الميكانيكية والهيدروليك وأنظمة التبريد",
        title_en: "Practical Competency Exam: Mechanical Maintenance, Hydraulics & HVAC",
        description_ar: "اختبار تطبيقي في تشخيص اهتزازات الآلات، المضخات الطاردة المركزية، دوائر التبريد، والرسومات الميكانيكية.",
        description_en: "Applied assessment covering machinery vibration diagnostics, centrifugal pumps, refrigeration cycles, and CAD tolerances.",
        duration_min: 10,
        pass_mark: 60,
        questions: [
          {
            id: "me-p1",
            prompt_ar: "ما السبب الأكثر شيوعاً لظاهرة التكهف (Cavitation) في المضخات الطاردة المركزية؟",
            prompt_en: "What is the primary cause of cavitation inside a centrifugal pump?",
            options_ar: [
              "انخفاض ضغط السحب المتاح (NPSHa) عن المطلوب وتكوّن فقاعات بخار تنهار داخل المروحة",
              "زيادة سماكة طلاء جسم المضخة",
              "ارتفاع مستوى الزيت في صندوق التروس",
              "تركيب صمام عدم رجوع في خط الطرد"
            ],
            options_en: [
              "Net Positive Suction Head available (NPSHa) dropping below required NPSHr, forming collapsing vapor bubbles",
              "Thick exterior paint coating on the casing",
              "High oil level in the gearbox",
              "Installing a check valve on the discharge line"
            ],
            correct_index: 0
          },
          {
            id: "me-p2",
            prompt_ar: "في الصيانة التنبؤية للمعدات الدوارة، ما الأداة الأساسية لاكتشاف اختلال المحاذاة (Misalignment) وتلف المحامل (Bearings) مبكراً؟",
            prompt_en: "In predictive maintenance of rotating machinery, which method detects shaft misalignment and bearing defects earliest?",
            options_ar: [
              "تحليل الاهتزازات الميكانيكية (Vibration Analysis) والتصوير الحراري",
              "تغيير لون الطلاء الخارجي",
              "زيادة سرعة الدوران فوق الحد الأقصى",
              "إزالة أغطية الأمان"
            ],
            options_en: [
              "Vibration spectrum analysis & infrared thermography",
              "Repainting the machine housing",
              "Running the shaft above rated RPM",
              "Removing safety guards"
            ],
            correct_index: 0
          },
          {
            id: "me-p3",
            prompt_ar: "في دورة التبريد الانضغاطية (HVAC)، ما المكون الذي يخفض ضغط ودرجة حرارة وسيط التبريد السائل قبل دخوله المبخر؟",
            prompt_en: "In a vapor-compression HVAC cycle, which component lowers refrigerant pressure and temperature before the evaporator?",
            options_ar: [
              "صمام التمدد (Expansion Valve)",
              "الضاغط (Compressor)",
              "المكثف (Condenser)",
              "مصفاة الزيت"
            ],
            options_en: [
              "Expansion Valve",
              "Compressor",
              "Condenser",
              "Oil Separator"
            ],
            correct_index: 0
          },
          {
            id: "me-p4",
            prompt_ar: "في الدوائر الهيدروليكية، ما وظيفة صمام تنفيس الضغط (Pressure Relief Valve)؟",
            prompt_en: "In a hydraulic power circuit, what is the role of the Pressure Relief Valve?",
            options_ar: [
              "حماية الدائرة والمكونات من ارتفاع الضغط فوق الحد الآمن بتحويل الفائض إلى الخزان",
              "زيادة لزوجة الزيت الهيدروليكي",
              "منع دخول الهواء عبر الفلتر",
              "تسريع حركة الأسطوانة بلا حدود"
            ],
            options_en: [
              "Protecting the circuit from overpressure by diverting excess flow back to the tank",
              "Increasing hydraulic oil viscosity",
              "Preventing air intake at the breather",
              "Increasing cylinder speed indefinitely"
            ],
            correct_index: 0
          },
          {
            id: "me-p5",
            prompt_ar: "عند ربط مسامير رأس الأسطوانة في محرك ديزل، ما الأداة والأسلوب الصحيحان؟",
            prompt_en: "When tightening cylinder head bolts on a diesel engine, what tool and sequence should be used?",
            options_ar: [
              "مفتاح العزم المعاير (Torque Wrench) وفق الترتيب الحلزوني من المنتصف إلى الأطراف",
              "مفتاح عادي بالشد العشوائي من طرف واحد",
              "مطرقة هوائية بأقصى قوة",
              "ترك المسامير دون عزم محدد"
            ],
            options_en: [
              "A calibrated Torque Wrench following a crisscross/spiral pattern from center outward",
              "A standard spanner tightened randomly from one side",
              "An impact gun at maximum setting",
              "Leaving bolts hand-tight"
            ],
            correct_index: 0
          }
        ]
      },
      attestation: {
        id: "att-me-1",
        specialization: "mechanical_engineering",
        badge_ar: "تزكية آلية — الهندسة الميكانيكية والصيانة",
        badge_en: "Automated Attestation — Mechanical Engineering",
        title_ar: "اختبار التزكية الآلية للهندسة الميكانيكية",
        title_en: "Automated Attestation Exam for Mechanical Engineering",
        description_ar: "يقيس المعايير العملية للصيانة الوقائية، الأنظمة الهيدروليكية، والتصميم الميكانيكي.",
        description_en: "Measures practical standards in preventive maintenance, hydraulics, and mechanical drafting.",
        duration_min: 8,
        pass_mark: 60,
        questions: [
          {
            id: "me-a1",
            prompt_ar: "ما وظيفة التفاوت الهندسي (GD&T) في الرسومات الميكانيكية التصنيعية؟",
            prompt_en: "What is the purpose of Geometric Dimensioning and Tolerancing (GD&T) on engineering drawings?",
            options_ar: [
              "تحديد الحدود المسموحة للأبعاد والشكل لضمان التوافق والتجميع الصحيح للأجزاء",
              "تقدير تكلفة الشحن البحري",
              "تلوين المخططات ثلاثية الأبعاد فقط",
              "استبدال الحسابات الحرارية"
            ],
            options_en: [
              "Defining allowable dimensional and geometric variations so manufactured parts fit reliably",
              "Estimating sea freight costs",
              "Coloring 3D CAD renders only",
              "Replacing thermal calculations"
            ],
            correct_index: 0
          },
          {
            id: "me-a2",
            prompt_ar: "متى يُفضّل استخدام الصيانة الوقائية المجدولة مقارنة بالصيانة عند العطل؟",
            prompt_en: "Why is scheduled preventive maintenance preferred over run-to-failure maintenance for critical plant assets?",
            options_ar: [
              "لتقليل التوقفات المفاجئة وإطالة عمر المعدات وخفض تكاليف الأعطال الكارثية",
              "لزيادة استهلاك قطع الغيار بلا داعٍ",
              "لإيقاف خط الإنتاج يومياً",
              "لإلغاء الحاجة لفنيي الصيانة"
            ],
            options_en: [
              "To minimize unplanned downtime, extend asset life, and prevent catastrophic failures",
              "To consume spare parts unnecessarily",
              "To halt production daily",
              "To eliminate maintenance technicians"
            ],
            correct_index: 0
          },
          {
            id: "me-a3",
            prompt_ar: "ما المؤشر الواضح لتلوث الزيت الهيدروليكي بالماء؟",
            prompt_en: "What visual sign typically indicates water contamination in hydraulic oil?",
            options_ar: [
              "تحوّل لون الزيت إلى مظهر حليبي غائم (Milky / Cloudy)",
              "ازدياد شفافية الزيت تماماً",
              "تحول لون الزيت إلى أخضر فاقع",
              "انخفاض مستوى الضوضاء تماماً"
            ],
            options_en: [
              "A milky or cloudy emulsified appearance",
              "Crystal-clear transparency",
              "Bright neon green color",
              "Complete elimination of pump noise"
            ],
            correct_index: 0
          },
          {
            id: "me-a4",
            prompt_ar: "ما الغرض من عمل فراغ (Vacuuming) لدائرة التكييف قبل شحن وسيط التبريد؟",
            prompt_en: "Why must an HVAC refrigeration circuit be evacuated with a vacuum pump before charging refrigerant?",
            options_ar: [
              "لإزالة الرطوبة والهواء غير القابل للتكثف ومنع تآكل الضاغط وانسداد الصمام",
              "لتبريد الغرفة قبل تشغيل الضاغط",
              "لزيادة ضغط الهواء داخل الأنابيب",
              "لاختبار استهلاك الكهرباء"
            ],
            options_en: [
              "To remove moisture and non-condensable air that cause acid corrosion and valve icing",
              "To cool the room before startup",
              "To pressurize pipes with ambient air",
              "To test electrical consumption"
            ],
            correct_index: 0
          },
          {
            id: "me-a5",
            prompt_ar: "أي أداة قياس ميكانيكية تعطي دقة تصل إلى 0.01 ملم عند قياس قطر محور دوار؟",
            prompt_en: "Which mechanical measuring instrument typically offers 0.01 mm precision for measuring a shaft outer diameter?",
            options_ar: ["الميكروميتر الخارجي (Outside Micrometer)", "شريط القياس القماشي", "المسطرة الخشبية", "الميزان المائي"],
            options_en: ["Outside Micrometer", "Cloth measuring tape", "Wooden ruler", "Spirit level"],
            correct_index: 0
          }
        ]
      },
      courses: [
        {
          id: "crs-me-1",
          specialization: "mechanical_engineering",
          title_ar: "الصيانة الوقائية والتشخيص بالاهتزازات للمعدات الصناعية",
          title_en: "Preventive Maintenance & Vibration Diagnostics for Industrial Machinery",
          provider_ar: "جامعة السودان للعلوم والتكنولوجيا — كلية الهندسة",
          provider_en: "Sudan University of Science and Technology — Engineering",
          duration_ar: "3 أسابيع (40 ساعة)",
          duration_en: "3 Weeks (40 Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "الصيانة الوقائية والتنبؤية للآلات",
          skill_en: "Preventive & Predictive Machinery Maintenance",
          target_level: 4
        },
        {
          id: "crs-me-2",
          specialization: "mechanical_engineering",
          title_ar: "تصميم وصيانة الأنظمة الهيدروليكية والمضخات",
          title_en: "Hydraulic Systems & Industrial Pumps Engineering",
          provider_ar: "جامعة كرري — مركز التدريب الهندسي",
          provider_en: "Karary University — Engineering Training Center",
          duration_ar: "أسبوعان (30 ساعة)",
          duration_en: "2 Weeks (30 Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "أنظمة الهيدروليك والمضخات والضواغط",
          skill_en: "Hydraulics, Pumps & Compressor Systems",
          target_level: 4
        },
        {
          id: "crs-me-3",
          specialization: "mechanical_engineering",
          title_ar: "أنظمة التبريد والتكييف المركزي (HVAC)",
          title_en: "Central HVAC & Industrial Refrigeration Systems",
          provider_ar: "مركز التدريب المهني السوداني الكوري (KOICA VTC)",
          provider_en: "KOICA Vocational Training Center — Khartoum",
          duration_ar: "أسبوعان",
          duration_en: "2 Weeks",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "أنظمة التكييف والتبريد الصناعي (HVAC)",
          skill_en: "Industrial HVAC & Refrigeration Systems",
          target_level: 3
        }
      ],
      jobs: [
        {
          id: "vac-me-1",
          specialization: "mechanical_engineering",
          title_ar: "مهندس صيانة ميكانيكية وخطوط إنتاج",
          title_en: "Mechanical Maintenance & Production Lines Engineer",
          org_ar: "شركة النيل للمطاحن والصناعات الغذائية",
          org_en: "Nile Milling & Food Industries Co.",
          sector_ar: "الميكانيكا والصناعة",
          sector_en: "Mechanics & Manufacturing",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          required_skills: [
            { code: "ME-PM", name_ar: "الصيانة الوقائية والتنبؤية للآلات", name_en: "Preventive & Predictive Machinery Maintenance", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: true },
            { code: "ME-HYD", name_ar: "أنظمة الهيدروليك والمضخات والضواغط", name_en: "Hydraulics, Pumps & Compressor Systems", req_level: 3, weight: 0.35, is_mandatory: true, is_informal: false },
            { code: "ME-CAD", name_ar: "الرسم الميكانيكي والتصميم بمساعدة الحاسوب (CAD)", name_en: "Mechanical Drafting & CAD Modeling", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        },
        {
          id: "vac-me-2",
          specialization: "mechanical_engineering",
          title_ar: "مهندس تبريد وتكييف مركزي (HVAC)",
          title_en: "HVAC & Industrial Refrigeration Engineer",
          org_ar: "شركة الموانئ والخدمات اللوجستية — بورتسودان",
          org_en: "Ports & Logistics Services Co. — Port Sudan",
          sector_ar: "الميكانيكا والصناعة",
          sector_en: "Mechanics & Manufacturing",
          state_ar: "البحر الأحمر",
          state_en: "Red Sea",
          required_skills: [
            { code: "ME-HVAC", name_ar: "أنظمة التكييف والتبريد الصناعي (HVAC)", name_en: "Industrial HVAC & Refrigeration Systems", req_level: 4, weight: 0.50, is_mandatory: true, is_informal: true },
            { code: "ME-PM", name_ar: "الصيانة الوقائية والتنبؤية للآلات", name_en: "Preventive & Predictive Machinery Maintenance", req_level: 3, weight: 0.30, is_mandatory: true, is_informal: true },
            { code: "ME-THM", name_ar: "المحركات الحرارية والمولدات الميكانيكية", name_en: "Thermal Engines & Mechanical Generators", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: true }
          ]
        },
        {
          id: "vac-me-3",
          specialization: "mechanical_engineering",
          title_ar: "مهندس مضخات ومحطات مياه ومولدات",
          title_en: "Pumping Stations & Diesel Generators Engineer",
          org_ar: "مؤسسة مياه ولاية نهر النيل — عطبرة",
          org_en: "River Nile State Water Authority — Atbara",
          sector_ar: "الميكانيكا والصناعة",
          sector_en: "Mechanics & Manufacturing",
          state_ar: "نهر النيل",
          state_en: "River Nile",
          required_skills: [
            { code: "ME-HYD", name_ar: "أنظمة الهيدروليك والمضخات والضواغط", name_en: "Hydraulics, Pumps & Compressor Systems", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: false },
            { code: "ME-THM", name_ar: "المحركات الحرارية والمولدات الميكانيكية", name_en: "Thermal Engines & Mechanical Generators", req_level: 4, weight: 0.35, is_mandatory: true, is_informal: true },
            { code: "ME-PM", name_ar: "الصيانة الوقائية والتنبؤية للآلات", name_en: "Preventive & Predictive Machinery Maintenance", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: true }
          ]
        }
      ]
    },

    civil_engineering: {
      practical: {
        id: "prac-ce-1",
        specialization: "civil_engineering",
        title_ar: "التقييم العملي: الهندسة الإنشائية والخرسانة وحساب الكميات",
        title_en: "Practical Competency Exam: Structural Concrete, Surveying & Site Safety",
        description_ar: "اختبار تطبيقي في اختبارات الخرسانة الطازجة، تسليح العناصر الإنشائية، الرفع المساحي، وسلامة مواقع التشييد.",
        description_en: "Applied assessment covering fresh concrete testing, rebar detailing, surveying leveling, and site safety.",
        duration_min: 10,
        pass_mark: 60,
        questions: [
          {
            id: "ce-p1",
            prompt_ar: "ما الغرض من اختبار الهبوط (Slump Test) للخرسانة الطازجة في الموقع قبل الصب؟",
            prompt_en: "What is the primary purpose of the Concrete Slump Test on-site before pouring?",
            options_ar: [
              "قياس قابلية التشغيل والتناسق (Workability) وثبات نسبة الماء إلى الأسمنت",
              "قياس مقاومة الضغط بعد 28 يوماً",
              "تحديد قطر حديد التسليح",
              "قياس ارتفاع المبنى الكلي"
            ],
            options_en: [
              "Checking fresh concrete workability and consistency of water-to-cement ratio",
              "Measuring 28-day compressive strength",
              "Determining reinforcing steel bar diameter",
              "Measuring total building elevation"
            ],
            correct_index: 0
          },
          {
            id: "ce-p2",
            prompt_ar: "في الكمرات الخرسانية المسلحة البسيطة (Simply Supported Beams)، أين يتركز حديد التسليح الرئيسي لمقاومة الشد؟",
            prompt_en: "In a simply supported reinforced concrete beam under gravity loads, where is main tensile rebar placed?",
            options_ar: [
              "في المنطقة السفلية من الكمرة حيث يتولد إجهاد الشد",
              "في منتصف الارتفاع فقط",
              "خارج الغطاء الخرساني تماماً",
              "لا تحتاج الكمرات إلى تسليح شد"
            ],
            options_en: [
              "In the bottom tension zone of the beam",
              "At the neutral axis only",
              "Outside the concrete cover",
              "Simply supported beams require no tension steel"
            ],
            correct_index: 0
          },
          {
            id: "ce-p3",
            prompt_ar: "ما أهمية الغطاء الخرساني (Concrete Cover) حول أسياخ حديد التسليح؟",
            prompt_en: "Why is adequate Concrete Cover essential around reinforcing steel bars?",
            options_ar: [
              "لحماية الحديد من التآكل والصدأ والحريق وضمان التماسك مع الخرسانة",
              "لتقليل وزن المبنى فقط",
              "لتسهيل دهان الجدران لاحقاً",
              "لتقليل كمية الأسمنت في الخلطة"
            ],
            options_en: [
              "To protect steel from corrosion and fire and ensure proper bond stress transfer",
              "Only to reduce building weight",
              "To make interior painting easier",
              "To reduce cement content in the mix"
            ],
            correct_index: 0
          },
          {
            id: "ce-p4",
            prompt_ar: "في أعمال المساحة، ما الفرق بين البنش مارك (Benchmark) ونقطة الدوران (Turning Point)؟",
            prompt_en: "In leveling surveys, what is a Benchmark (BM)?",
            options_ar: [
              "نقطة مرجعية ثابتة ومعروفة المنسوب بدقة يُنسب إليها قياس مناسيب المشروع",
              "زاوية انحراف حديد التسليح",
              "عمق الحفر المؤقت للخندق",
              "نقطة توقف الخلاطة الخرسانية"
            ],
            options_en: [
              "A permanent reference point with a known exact elevation used as a survey datum",
              "A rebar bending angle",
              "A temporary trench excavation depth",
              "A concrete mixer parking spot"
            ],
            correct_index: 0
          },
          {
            id: "ce-p5",
            prompt_ar: "عند الحفر لأساسات بعمق يتجاوز 1.5 متر في تربة مفككة، ما إجراء السلامة الإلزامي؟",
            prompt_en: "When excavating foundation trenches deeper than 1.5 m in loose soil, what safety measure is mandatory?",
            options_ar: [
              "تدعيم جوانب الحفر (Shoring/Sloping) وتأمين مسارات خروج ومنع تراكم الأحمال على الحافة",
              "زيادة عدد العمال داخل الحفرة لتسريع العمل",
              "غمر الحفرة بالماء أثناء وجود العمال",
              "إزالة الحواجز التحذيرية المحيطة"
            ],
            options_en: [
              "Installing shoring or proper sloping, providing safe egress, and keeping spoil away from edges",
              "Adding more workers inside the trench",
              "Flooding the trench while workers are inside",
              "Removing perimeter warning barricades"
            ],
            correct_index: 0
          }
        ]
      },
      attestation: {
        id: "att-ce-1",
        specialization: "civil_engineering",
        badge_ar: "تزكية آلية — الهندسة المدنية والمعمارية",
        badge_en: "Automated Attestation — Civil & Architectural Engineering",
        title_ar: "اختبار التزكية الآلية للهندسة المدنية وإدارة المواقع",
        title_en: "Automated Attestation Exam for Civil & Structural Engineering",
        description_ar: "تقييم عملي لكفاءات الخرسانة، جداول الكميات BOQ، والرسم المعماري الهندسي.",
        description_en: "Practical verification of structural concrete, BOQ estimation, and architectural drafting competencies.",
        duration_min: 8,
        pass_mark: 60,
        questions: [
          {
            id: "ce-a1",
            prompt_ar: "متى يتم أخذ مكعبات اختبار مقاومة الضغط للخرسانة وكسرها معيارياً؟",
            prompt_en: "At what standard ages are concrete cubes commonly tested for compressive strength?",
            options_ar: ["7 أيام و 28 يوماً", "ساعة واحدة و 3 ساعات", "سنة واحدة فقط", "قبل إضافة الماء"],
            options_en: ["7 days and 28 days", "1 hour and 3 hours", "1 year only", "Before adding water"],
            correct_index: 0
          },
          {
            id: "ce-a2",
            prompt_ar: "ما وظيفة الكانات (Stirrups) في الأعمدة والكمرات الخرسانية؟",
            prompt_en: "What is the primary structural role of stirrups/ties in beams and columns?",
            options_ar: [
              "مقاومة قوى القص (Shear) ومنع انبعاج الأسياخ الطولية وتثبيتها",
              "حمل التشطيبات الكهربائية",
              "زيادة مسامية الخرسانة",
              "منع جفاف الأسمنت"
            ],
            options_en: [
              "Resisting shear forces, preventing longitudinal bar buckling, and confining the concrete core",
              "Supporting electrical conduits",
              "Increasing concrete porosity",
              "Preventing cement hydration"
            ],
            correct_index: 0
          },
          {
            id: "ce-a3",
            prompt_ar: "في جدول الكميات (BOQ)، بأي وحدة تُحسب أعمال الخرسانة المسلحة للأساسات والأعمدة عادة؟",
            prompt_en: "In a Bill of Quantities (BOQ), in what unit are reinforced concrete footings and columns normally measured?",
            options_ar: ["المتر المكعب (m³)", "المتر الطولي فقط", "اللتر", "الكيلووات"],
            options_en: ["Cubic meter (m³)", "Linear meter only", "Liter", "Kilowatt"],
            correct_index: 0
          },
          {
            id: "ce-a4",
            prompt_ar: "ما الغرض من معالجة الخرسانة بالماء (Curing) بعد الصب؟",
            prompt_en: "Why is wet curing of freshly poured concrete essential during the first days?",
            options_ar: [
              "للحفاظ على الرطوبة اللازمة لإتمام تفاعل الإماهة وتحقيق المقاومة التصميمية ومنع الشروخ",
              "لتقليل لون الأسمنت الفاتح",
              "لغسل حديد التسليح بعد الصب",
              "لزيادة التبخر السريع"
            ],
            options_en: [
              "To retain moisture for cement hydration, reach design strength, and prevent shrinkage cracking",
              "To lighten cement color",
              "To wash rebar after pouring",
              "To accelerate surface evaporation"
            ],
            correct_index: 0
          },
          {
            id: "ce-a5",
            prompt_ar: "في برامج CAD، ما فائدة تنظيم عناصر المخطط في طبقات (Layers)؟",
            prompt_en: "In AutoCAD/BIM drafting, why are elements organized into separate Layers?",
            options_ar: [
              "للفصل المنطقي بين الأنظمة الإنشائية والمعمارية والكهربائية وتسهيل التحكم والطباعة",
              "لإخفاء أخطاء القياسات",
              "لتكبير حجم الملف دون سبب",
              "لتحويل الرسم ثنائي الأبعاد إلى نص"
            ],
            options_en: [
              "Separating structural, architectural, and MEP systems cleanly for visibility control and plotting",
              "Hiding dimensional errors",
              "Inflating file size unnecessarily",
              "Converting 2D drawings to plain text"
            ],
            correct_index: 0
          }
        ]
      },
      courses: [
        {
          id: "crs-ce-1",
          specialization: "civil_engineering",
          title_ar: "تصميم المنشآت الخرسانية وإدارة الجودة بالمواقع",
          title_en: "Reinforced Concrete Design & Site Quality Assurance",
          provider_ar: "جامعة الخرطوم — كلية الهندسة والعمارة",
          provider_en: "University of Khartoum — Faculty of Engineering",
          duration_ar: "3 أسابيع (40 ساعة)",
          duration_en: "3 Weeks (40 Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "التحليل الإنشائي وتصميم الخرسانة المسلحة",
          skill_en: "Structural Analysis & Reinforced Concrete",
          target_level: 4
        },
        {
          id: "crs-ce-2",
          specialization: "civil_engineering",
          title_ar: "النمذجة المعمارية وحساب الكميات (AutoCAD / BIM / BOQ)",
          title_en: "BIM Drafting & Quantity Surveying (AutoCAD / BOQ)",
          provider_ar: "جامعة السودان للعلوم والتكنولوجيا (SUST)",
          provider_en: "Sudan University of Science and Technology (SUST)",
          duration_ar: "أسبوعان (30 ساعة)",
          duration_en: "2 Weeks (30 Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "حساب الكميات والمواصفات وإدارة المواقع",
          skill_en: "Quantity Surveying (BOQ) & Site Supervision",
          target_level: 4
        },
        {
          id: "crs-ce-3",
          specialization: "civil_engineering",
          title_ar: "المساحة الأرضية الحديثة باستخدام Total Station & GPS",
          title_en: "Modern Land Surveying with Total Station & RTK GPS",
          provider_ar: "جامعة الجزيرة — ود مدني",
          provider_en: "University of Gezira — Wad Madani",
          duration_ar: "أسبوعان",
          duration_en: "2 Weeks",
          state_ar: "الجزيرة",
          state_en: "Gezira",
          skill_ar: "المساحة الأرضية وأجهزة الرفع المساحي",
          skill_en: "Land Surveying & Total Station Leveling",
          target_level: 3
        }
      ],
      jobs: [
        {
          id: "vac-ce-1",
          specialization: "civil_engineering",
          title_ar: "مهندس موقع وإشراف إنشائي (مشاريع المباني والطرق)",
          title_en: "Civil Site & Structural Supervision Engineer",
          org_ar: "شركة الأمل للإنشاءات ومشاريع البنية التحتية",
          org_en: "Al-Amal Construction & Infrastructure Co.",
          sector_ar: "البناء والتشييد",
          sector_en: "Construction & Infrastructure",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          required_skills: [
            { code: "CE-STR", name_ar: "التحليل الإنشائي وتصميم الخرسانة المسلحة", name_en: "Structural Analysis & Reinforced Concrete", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: false },
            { code: "CE-BOQ", name_ar: "حساب الكميات والمواصفات وإدارة المواقع", name_en: "Quantity Surveying (BOQ) & Site Supervision", req_level: 3, weight: 0.35, is_mandatory: true, is_informal: false },
            { code: "CE-SAF", name_ar: "جودة المواد والسلامة في مواقع التشييد", name_en: "Materials Testing & Construction Site Safety", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: true }
          ]
        },
        {
          id: "vac-ce-2",
          specialization: "civil_engineering",
          title_ar: "مهندس حصر كميات ومواصفات (QS Engineer)",
          title_en: "Quantity Surveyor & Contracts Engineer (QS)",
          org_ar: "مؤسسة البناء الحديث — بورتسودان",
          org_en: "Modern Building Corp. — Port Sudan",
          sector_ar: "البناء والتشييد",
          sector_en: "Construction & Infrastructure",
          state_ar: "البحر الأحمر",
          state_en: "Red Sea",
          required_skills: [
            { code: "CE-BOQ", name_ar: "حساب الكميات والمواصفات وإدارة المواقع", name_en: "Quantity Surveying (BOQ) & Site Supervision", req_level: 4, weight: 0.50, is_mandatory: true, is_informal: false },
            { code: "CE-CAD", name_ar: "الرسم الهندسي والنمذجة المعمارية (AutoCAD / BIM)", name_en: "Architectural Drafting & BIM (AutoCAD)", req_level: 3, weight: 0.30, is_mandatory: true, is_informal: false },
            { code: "CE-STR", name_ar: "التحليل الإنشائي وتصميم الخرسانة المسلحة", name_en: "Structural Analysis & Reinforced Concrete", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        },
        {
          id: "vac-ce-3",
          specialization: "civil_engineering",
          title_ar: "مهندس مساحة وتخطيط طرق وجسور",
          title_en: "Roads & Bridges Surveying Engineer",
          org_ar: "مشاريع التنمية العمرانية — ود مدني",
          org_en: "Urban Development Projects — Wad Madani",
          sector_ar: "البناء والتشييد",
          sector_en: "Construction & Infrastructure",
          state_ar: "الجزيرة",
          state_en: "Gezira",
          required_skills: [
            { code: "CE-SRV", name_ar: "المساحة الأرضية وأجهزة الرفع المساحي", name_en: "Land Surveying & Total Station Leveling", req_level: 4, weight: 0.50, is_mandatory: true, is_informal: false },
            { code: "CE-CAD", name_ar: "الرسم الهندسي والنمذجة المعمارية (AutoCAD / BIM)", name_en: "Architectural Drafting & BIM (AutoCAD)", req_level: 3, weight: 0.30, is_mandatory: false, is_informal: false },
            { code: "CE-SAF", name_ar: "جودة المواد والسلامة في مواقع التشييد", name_en: "Materials Testing & Construction Site Safety", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: true }
          ]
        }
      ]
    },

    accounting_finance: {
      practical: {
        id: "prac-af-1",
        specialization: "accounting_finance",
        title_ar: "التقييم العملي: المعايير المحاسبية الدولية والتحليل المالي والمصرفي",
        title_en: "Practical Competency Exam: IFRS Accounting, Financial Analysis & Banking",
        description_ar: "يقيس إتقانك للقوائم المالية، نسب السيولة، التسوية البنكية، مبادئ الاستحقاق، والضوابط المصرفية.",
        description_en: "Evaluates proficiency in financial statements, liquidity ratios, bank reconciliation, accrual basis, and banking controls.",
        duration_min: 10,
        pass_mark: 60,
        questions: [
          {
            id: "af-p1",
            prompt_ar: "ما المعادلة المحاسبية الأساسية التي تقوم عليها قائمة المركز المالي (الميزانية العمومية)؟",
            prompt_en: "What is the fundamental accounting equation underlying the Balance Sheet?",
            options_ar: [
              "الأصول = الالتزامات + حقوق الملكية",
              "الإيرادات = الأصول - المصروفات",
              "صافي الربح = النقدية + المخزون",
              "الالتزامات = الأصول + حقوق الملكية"
            ],
            options_en: [
              "Assets = Liabilities + Equity",
              "Revenue = Assets - Expenses",
              "Net Profit = Cash + Inventory",
              "Liabilities = Assets + Equity"
            ],
            correct_index: 0
          },
          {
            id: "af-p2",
            prompt_ar: "وفق مبدأ الاستحقاق المحاسبي (Accrual Basis)، متى يتم الاعتراف بالإيراد؟",
            prompt_en: "Under the Accrual Basis of accounting, when is revenue recognized?",
            options_ar: [
              "عند اكتسابه وتقديم الخدمة أو تسليم السلعة فعلياً بغض النظر عن موعد التحصيل النقدي",
              "عند استلام النقدية في الخزينة فقط",
              "في نهاية السنة المالية فقط",
              "عند توقيع مسودة العرض الأولية"
            ],
            options_en: [
              "When earned upon delivery of goods/services, regardless of when cash is received",
              "Only when cash enters the vault",
              "Only on December 31",
              "When drafting a proposal"
            ],
            correct_index: 0
          },
          {
            id: "af-p3",
            prompt_ar: "ما القيمة التي تقيسها «نسبة التداول» (Current Ratio = الأصول المتداولة ÷ الالتزامات المتداولة)؟",
            prompt_en: "What does the Current Ratio (Current Assets / Current Liabilities) measure?",
            options_ar: [
              "قدرة المنشأة على سداد التزاماتها قصيرة الأجل باستخدام أصولها المتداولة",
              "معدل دوران الموظفين",
              "هامش الربح الإجمالي على المبيعات فقط",
              "نسبة التضخم السنوي"
            ],
            options_en: [
              "Short-term liquidity and ability to cover near-term obligations with current assets",
              "Employee turnover rate",
              "Gross profit margin on sales only",
              "Annual inflation rate"
            ],
            correct_index: 0
          },
          {
            id: "af-p4",
            prompt_ar: "ما الهدف من إعداد «مذكرة التسوية البنكية» (Bank Reconciliation) شهرياً؟",
            prompt_en: "Why is a monthly Bank Reconciliation prepared?",
            options_ar: [
              "لمطابقة رصيد الدفاتر المحاسبية مع كشف الحساب البنكي وتفسير الفروقات كالشيكات المعلقة",
              "لإلغاء الحساب البنكي نهائياً",
              "لحساب رواتب الموظفين فقط",
              "لتحديد سعر الصرف الرسمي"
            ],
            options_en: [
              "To reconcile ledger cash balances with bank statements and identify timing items like unpresented checks",
              "To close the corporate bank account",
              "To compute payroll taxes only",
              "To set official exchange rates"
            ],
            correct_index: 0
          },
          {
            id: "af-p5",
            prompt_ar: "أي قائمة مالية تُظهر التدفقات النقدية الداخلة والخارجة مصنفةً إلى أنشطة تشغيلية واستثمارية وتمويلية؟",
            prompt_en: "Which financial statement classifies cash inflows and outflows into operating, investing, and financing activities?",
            options_ar: [
              "قائمة التدفقات النقدية (Cash Flow Statement)",
              "ميزان المراجعة",
              "قائمة الدخل الشامل فقط",
              "كشف الجرد المخزني"
            ],
            options_en: [
              "Statement of Cash Flows",
              "Trial Balance",
              "Income Statement only",
              "Inventory Stock Sheet"
            ],
            correct_index: 0
          }
        ]
      },
      attestation: {
        id: "att-af-1",
        specialization: "accounting_finance",
        badge_ar: "تزكية آلية — المحاسبة والمالية والمصارف",
        badge_en: "Automated Attestation — Accounting & Finance",
        title_ar: "اختبار التزكية الآلية للمحاسبة والتحليل المالي",
        title_en: "Automated Attestation Exam for Accounting & Financial Analysis",
        description_ar: "تحقق معياري من مهارات التدقيق، النمذجة المالية، وإجراءات الامتثال المصرفي.",
        description_en: "Standardized verification of auditing, financial modeling, and banking compliance skills.",
        duration_min: 8,
        pass_mark: 60,
        questions: [
          {
            id: "af-a1",
            prompt_ar: "في الرقابة الداخلية للمنشآت، لماذا يُطبق مبدأ «فصل المهام» (Segregation of Duties)؟",
            prompt_en: "In internal financial controls, why is Segregation of Duties enforced?",
            options_ar: [
              "لمنع فرد واحد من تنفيذ العملية المالية واعتمادها وتسجيلها مما يحد من الاحتيال والأخطاء",
              "لتقليل عدد الموظفين في القسم",
              "لتأخير إصدار التقارير المالية",
              "لإلغاء دور المراجع الخارجي"
            ],
            options_en: [
              "To prevent any single person from authorizing, executing, and recording a transaction, reducing fraud risk",
              "To reduce accounting headcount",
              "To delay monthly closing",
              "To eliminate external audits"
            ],
            correct_index: 0
          },
          {
            id: "af-a2",
            prompt_ar: "ما المقصود بمؤشر صافي القيمة الحالية (NPV) عند تقييم مشروع استثماري؟",
            prompt_en: "What does a positive Net Present Value (NPV > 0) indicate when evaluating an investment project?",
            options_ar: [
              "أن التدفقات النقدية المخصومة تتجاوز التكلفة الأولية ويحقق المشروع عائداً يتجاوز تكلفة رأس المال",
              "أن المشروع سيحقق خسارة مؤكدة",
              "أن فترة الاسترداد لا نهائية",
              "أن الضرائب تساوي صفراً"
            ],
            options_en: [
              "Discounted future cash inflows exceed initial cost, creating value above the cost of capital",
              "The project will incur a guaranteed loss",
              "The payback period is infinite",
              "Tax liability is zero"
            ],
            correct_index: 0
          },
          {
            id: "af-a3",
            prompt_ar: "في المصارف، ما المقصود بسياسة «اعرف عميلك» (KYC) ومكافحة غسل الأموال (AML)؟",
            prompt_en: "In banking compliance, what is the purpose of KYC (Know Your Customer) and AML controls?",
            options_ar: [
              "التحقق من هوية العملاء ومصدر الأموال ورصد المعاملات المشبوهة لحماية النظام المصرفي",
              "توزيع أرباح الأسهم على المودعين",
              "تسويق البطاقات الائتمانية فقط",
              "حساب الفوائد المركبة على القروض"
            ],
            options_en: [
              "Verifying customer identity, source of funds, and monitoring suspicious activity to protect financial integrity",
              "Distributing dividends to depositors",
              "Marketing credit cards only",
              "Calculating loan interest"
            ],
            correct_index: 0
          },
          {
            id: "af-a4",
            prompt_ar: "ما الفرق الأساسي بين تكلفة البضاعة المباعة (COGS) والمصروفات التشغيلية (OpEx)؟",
            prompt_en: "What distinguishes Cost of Goods Sold (COGS) from Operating Expenses (OpEx)?",
            options_ar: [
              "COGS ترتبط مباشرة بإنتاج أو شراء السلعة المباعة، بينما OpEx تشمل الإيجارات والإدارة والتسويق",
              "COGS تُدفع نقداً فقط و OpEx بالآجل",
              "لا يوجد فرق محاسبي بينهما",
              "OpEx تظهر في الميزانية العمومية وليس قائمة الدخل"
            ],
            options_en: [
              "COGS covers direct production/purchase costs of sold goods; OpEx covers SG&A like rent and marketing",
              "COGS is cash-only and OpEx is credit-only",
              "There is no accounting distinction",
              "OpEx appears on the Balance Sheet rather than Income Statement"
            ],
            correct_index: 0
          },
          {
            id: "af-a5",
            prompt_ar: "أي دالة في برامج الجداول المالية (Excel) تُستخدم لحساب القيمة الحالية الصافية لسلسلة تدفقات نقدية دورية؟",
            prompt_en: "Which spreadsheet function computes Net Present Value for a series of periodic cash flows?",
            options_ar: ["NPV()", "COUNTIF()", "CONCAT()", "VLOOKUP()"],
            options_en: ["NPV()", "COUNTIF()", "CONCAT()", "VLOOKUP()"],
            correct_index: 0
          }
        ]
      },
      courses: [
        {
          id: "crs-af-1",
          specialization: "accounting_finance",
          title_ar: "المعايير الدولية للتقارير المالية (IFRS) والنظم المصرفية",
          title_en: "International Financial Reporting Standards (IFRS) & Banking",
          provider_ar: "جامعة النيلين — كلية التجارة والاقتصاد",
          provider_en: "Al-Neelain University — Faculty of Commerce & Economics",
          duration_ar: "3 أسابيع (36 ساعة)",
          duration_en: "3 Weeks (36 Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "المحاسبة المالية وإعداد القوائم (IFRS)",
          skill_en: "Financial Accounting & Reporting (IFRS)",
          target_level: 4
        },
        {
          id: "crs-af-2",
          specialization: "accounting_finance",
          title_ar: "النمذجة المالية وتحليل البيانات المتقدم (Excel & Power BI)",
          title_en: "Financial Modeling & BI Analytics (Excel & Power BI)",
          provider_ar: "جامعة البحر الأحمر — بورتسودان",
          provider_en: "Red Sea University — Port Sudan",
          duration_ar: "أسبوعان (24 ساعة)",
          duration_en: "2 Weeks (24 Hours)",
          state_ar: "البحر الأحمر",
          state_en: "Red Sea",
          skill_ar: "النمذجة المالية وتحليل البيانات (Excel / BI)",
          skill_en: "Financial Modeling & Spreadsheet Analytics",
          target_level: 4
        },
        {
          id: "crs-af-3",
          specialization: "accounting_finance",
          title_ar: "التدقيق الداخلي والامتثال المصرفي وإدارة المخاطر",
          title_en: "Internal Auditing, AML/KYC Compliance & Risk Management",
          provider_ar: "جامعة أم درمان الإسلامية",
          provider_en: "Omdurman Islamic University",
          duration_ar: "أسبوعان",
          duration_en: "2 Weeks",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "العمليات المصرفية والامتثال وإدارة المخاطر",
          skill_en: "Banking Operations, Compliance & Risk Control",
          target_level: 4
        }
      ],
      jobs: [
        {
          id: "vac-af-1",
          specialization: "accounting_finance",
          title_ar: "محلل مالي ومحاسب تقارير دولية (IFRS)",
          title_en: "Financial Analyst & IFRS Accountant",
          org_ar: "مجموعة المصارف الوطنية — الخرطوم وبورتسودان",
          org_en: "National Banking Group — Khartoum & Port Sudan",
          sector_ar: "المال والمصارف",
          sector_en: "Finance & Banking",
          state_ar: "البحر الأحمر",
          state_en: "Red Sea",
          required_skills: [
            { code: "AF-IFRS", name_ar: "المحاسبة المالية وإعداد القوائم (IFRS)", name_en: "Financial Accounting & Reporting (IFRS)", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: false },
            { code: "AF-MOD", name_ar: "النمذجة المالية وتحليل البيانات (Excel / BI)", name_en: "Financial Modeling & Spreadsheet Analytics", req_level: 4, weight: 0.35, is_mandatory: true, is_informal: false },
            { code: "AF-AUD", name_ar: "المراجعة الداخلية والتدقيق الضريبي", name_en: "Internal Auditing & Tax Compliance", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        },
        {
          id: "vac-af-2",
          specialization: "accounting_finance",
          title_ar: "مسؤول امتثال مصرفي وإدارة مخاطر ائتمانية",
          title_en: "Banking Compliance & Credit Risk Officer",
          org_ar: "بنك النيل للاستثمار والتنمية",
          org_en: "Nile Investment & Development Bank",
          sector_ar: "المال والمصارف",
          sector_en: "Finance & Banking",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          required_skills: [
            { code: "AF-BNK", name_ar: "العمليات المصرفية والامتثال وإدارة المخاطر", name_en: "Banking Operations, Compliance & Risk Control", req_level: 4, weight: 0.50, is_mandatory: true, is_informal: false },
            { code: "AF-AUD", name_ar: "المراجعة الداخلية والتدقيق الضريبي", name_en: "Internal Auditing & Tax Compliance", req_level: 3, weight: 0.30, is_mandatory: true, is_informal: false },
            { code: "AF-ERP", name_ar: "أنظمة تخطيط الموارد المالية (ERP)", name_en: "Enterprise Financial ERP Systems", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        },
        {
          id: "vac-af-3",
          specialization: "accounting_finance",
          title_ar: "مراجع حسابات ومشرف أنظمة مالية (ERP)",
          title_en: "Internal Auditor & Financial ERP Specialist",
          org_ar: "شركة السكر السودانية — النيل الأبيض",
          org_en: "Sudanese Sugar Company — White Nile",
          sector_ar: "المال والمصارف",
          sector_en: "Finance & Banking",
          state_ar: "النيل الأبيض",
          state_en: "White Nile",
          required_skills: [
            { code: "AF-ERP", name_ar: "أنظمة تخطيط الموارد المالية (ERP)", name_en: "Enterprise Financial ERP Systems", req_level: 4, weight: 0.40, is_mandatory: true, is_informal: false },
            { code: "AF-AUD", name_ar: "المراجعة الداخلية والتدقيق الضريبي", name_en: "Internal Auditing & Tax Compliance", req_level: 4, weight: 0.40, is_mandatory: true, is_informal: false },
            { code: "AF-IFRS", name_ar: "المحاسبة المالية وإعداد القوائم (IFRS)", name_en: "Financial Accounting & Reporting (IFRS)", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        }
      ]
    },

    business_admin: {
      practical: {
        id: "prac-ba-1",
        specialization: "business_admin",
        title_ar: "التقييم العملي: إدارة المشاريع والموارد البشرية وسلاسل الإمداد",
        title_en: "Practical Competency Exam: Project Management, HR & Supply Chain Operations",
        description_ar: "يقيس قدراتك في إدارة المسار الحرج للمشاريع، استقطاب الكفاءات الموضوعي، تخطيط المشتريات، ومؤشرات الأداء KPIs.",
        description_en: "Assesses practical mastery of critical path project management, competency-based HR, procurement, and KPI analytics.",
        duration_min: 10,
        pass_mark: 60,
        questions: [
          {
            id: "ba-p1",
            prompt_ar: "في إدارة المشاريع، ما المقصود بـ «المسار الحرج» (Critical Path)؟",
            prompt_en: "In project scheduling, what is the Critical Path?",
            options_ar: [
              "أطول سلسلة من الأنشطة المترابطة التي تحدد أقصر مدة ممكنة لإنجاز المشروع دون هامش تأخير",
              "قائمة المهام الأقل أهمية في المشروع",
              "الميزانية الاحتياطية للمشتريات",
              "اجتماع إغلاق المشروع فقط"
            ],
            options_en: [
              "The longest sequence of dependent tasks determining the shortest possible project duration (zero float)",
              "The list of lowest-priority tasks",
              "The procurement contingency budget",
              "The final project closure meeting only"
            ],
            correct_index: 0
          },
          {
            id: "ba-p2",
            prompt_ar: "عند تقييم المتقدمين لوظيفة عبر المقابلات المنظمة (Structured Interviews)، ما الممارسة التي تعزز العدالة والموضوعية؟",
            prompt_en: "Which practice maximizes fairness and predictive validity in Structured Hiring Interviews?",
            options_ar: [
              "طرح أسئلة موحدة مرتبطة بالكفاءات المطلوبة وتقييم الإجابات وفق سلم درجات معياري (Rubric)",
              "الاعتماد على الانطباع الشخصي دون معايير مكتوبة",
              "تغيير الأسئلة حسب معرفة المرشح الشخصية",
              "إعطاء الأولوية للعمر والمنطقة بدلاً من المهارة"
            ],
            options_en: [
              "Asking standardized competency-based questions scored against an objective rubric",
              "Relying on gut feeling without written criteria",
              "Varying questions based on personal acquaintance",
              "Prioritizing age or region over verified skills"
            ],
            correct_index: 0
          },
          {
            id: "ba-p3",
            prompt_ar: "في إدارة المخزون وسلاسل الإمداد، ما المقصود بـ «نقطة إعادة الطلب» (Reorder Point)؟",
            prompt_en: "In supply chain inventory management, what is the Reorder Point (ROP)?",
            options_ar: [
              "مستوى المخزون الذي يجب عنده إصدار أمر شراء جديد لتفادي نفاد المخزون خلال مهلة التوريد",
              "أقصى سعة للمستودع بعد التلف",
              "نسبة الخصم التجاري من المورد",
              "تكلفة النقل الجوي للبضائع"
            ],
            options_en: [
              "The inventory threshold at which a new replenishment order must be placed to avoid stockouts during lead time",
              "Maximum warehouse capacity after spoilage",
              "Supplier bulk discount percentage",
              "Air freight shipping surcharge"
            ],
            correct_index: 0
          },
          {
            id: "ba-p4",
            prompt_ar: "ما شروط صياغة مؤشر الأداء الرئيسي الفعال (SMART Objective / KPI)؟",
            prompt_en: "What does the SMART framework stand for when setting organizational KPIs?",
            options_ar: [
              "محدد، قابل للقياس، قابل للتحقيق، ذو صلة، ومقيد بزمن",
              "سريع، مبهم، متغير، تلقائي، عشوائي",
              "سري، مالي فقط، داخلي، غير قابل للمراجعة",
              "نظري، مطوّل، غير مرتبط بأهداف العمل"
            ],
            options_en: [
              "Specific, Measurable, Achievable, Relevant, and Time-bound",
              "Swift, Mysterious, Arbitrary, Random, Theoretical",
              "Secret, Monetary-only, Unreviewed",
              "Theoretical and unaligned with goals"
            ],
            correct_index: 0
          },
          {
            id: "ba-p5",
            prompt_ar: "ما الغرض من مصفوفة RACI في حوكمة فرق العمل؟",
            prompt_en: "What is the purpose of a RACI matrix in team governance?",
            options_ar: [
              "توضيح أدوار التنفيذ والمساءلة والاستشارة والإعلام لكل مهمة منعاً لتضارب الصلاحيات",
              "حساب رواتب ساعات العمل الإضافي",
              "جدولة الصيانة الكهربائية للمكاتب",
              "إعداد الإقرار الضريبي السنوي"
            ],
            options_en: [
              "Clarifying Responsible, Accountable, Consulted, and Informed roles per deliverable to eliminate ambiguity",
              "Calculating overtime payroll",
              "Scheduling office electrical maintenance",
              "Preparing annual tax filings"
            ],
            correct_index: 0
          }
        ]
      },
      attestation: {
        id: "att-ba-1",
        specialization: "business_admin",
        badge_ar: "تزكية آلية — إدارة الأعمال والموارد البشرية",
        badge_en: "Automated Attestation — Business Administration & HR",
        title_ar: "اختبار التزكية الآلية لإدارة الأعمال والموارد البشرية",
        title_en: "Automated Attestation Exam for Business & HR Management",
        description_ar: "اختبار موضوعي لقياس كفاءات التخطيط، سلسلة الإمداد، وتقييم الأداء المؤسسي.",
        description_en: "Objective exam certifying skills in strategic planning, procurement, and organizational HR.",
        duration_min: 8,
        pass_mark: 60,
        questions: [
          {
            id: "ba-a1",
            prompt_ar: "في تحليل SWOT الاستراتيجي، ما العناصر التي تمثل البيئة الخارجية للمؤسسة؟",
            prompt_en: "In a SWOT analysis, which two dimensions represent the external environment?",
            options_ar: [
              "الفرص والتهديدات (Opportunities & Threats)",
              "نقاط القوة والضعف (Strengths & Weaknesses)",
              "الميزانية والأصول الثابتة",
              "الرواتب والإجازات"
            ],
            options_en: [
              "Opportunities & Threats",
              "Strengths & Weaknesses",
              "Budgets & Fixed Assets",
              "Salaries & Leave"
            ],
            correct_index: 0
          },
          {
            id: "ba-a2",
            prompt_ar: "ما المؤشر الذي يقيس كفاءة الاحتفاظ بالموظفين داخل المؤسسة خلال عام؟",
            prompt_en: "Which HR metric measures how well an organization retains its workforce over a year?",
            options_ar: [
              "معدل دوران الموظفين ونسبة الاستبقاء (Turnover & Retention Rate)",
              "تكلفة الإعلان التسويقي",
              "نسبة السيولة النقدية",
              "زمن تشغيل الخادم"
            ],
            options_en: [
              "Employee Turnover & Retention Rate",
              "Advertising click rate",
              "Cash liquidity ratio",
              "Server uptime"
            ],
            correct_index: 0
          },
          {
            id: "ba-a3",
            prompt_ar: "في المشتريات المؤسسية، ما الخطوة الأساسية عند استلام العروض من الموردين؟",
            prompt_en: "In corporate procurement, what ensures transparency when evaluating vendor bids?",
            options_ar: [
              "التقييم الفني والمالي وفق مصفوفة معايير معلنة مسبقاً ومقارنة العروض بموضوعية",
              "اختيار أول عرض يصل دون مراجعة المواصفات",
              "تجاهل شروط الضمان والتسليم",
              "إبرام العقد شفهياً بدون توثيق"
            ],
            options_en: [
              "Evaluating technical and commercial bids objectively against pre-defined scoring criteria",
              "Selecting the first bid received without checking specs",
              "Ignoring warranty and delivery terms",
              "Making undocumented verbal agreements"
            ],
            correct_index: 0
          },
          {
            id: "ba-a4",
            prompt_ar: "ما الفائدة من منهجية التعلّم السريع وتصحيح المسار (PDCA Cycle) في إدارة العمليات؟",
            prompt_en: "What does the PDCA (Plan-Do-Check-Act) cycle enable in operations management?",
            options_ar: [
              "التحسين المستمر للجودة وتقليل الهدر عبر دورات اختبار وتقييم منظمة",
              "إيقاف تطوير المنتجات نهائياً",
              "زيادة البيروقراطية الإدارية",
              "فصل الموظفين كل شهر"
            ],
            options_en: [
              "Continuous quality improvement and waste reduction through iterative testing and feedback",
              "Halting product improvements",
              "Increasing administrative bureaucracy",
              "Monthly staff layoffs"
            ],
            correct_index: 0
          },
          {
            id: "ba-a5",
            prompt_ar: "ما المقصود بمخزون الأمان (Safety Stock) في سلاسل الإمداد؟",
            prompt_en: "What is Safety Stock in supply chain logistics?",
            options_ar: [
              "كمية احتياطية إضافية لتغطية تذبذب الطلب أو تأخر الشحنات غير المتوقع",
              "البضاعة التالفة المعدة للإتلاف",
              "معدات السلامة الشخصية فقط",
              "المبيعات المؤجلة للعام القادم"
            ],
            options_en: [
              "Buffer inventory held to absorb unexpected demand spikes or supplier delivery delays",
              "Damaged goods awaiting disposal",
              "Personal protective equipment only",
              "Next year's deferred sales"
            ],
            correct_index: 0
          }
        ]
      },
      courses: [
        {
          id: "crs-ba-1",
          specialization: "business_admin",
          title_ar: "إدارة المشاريع الاحترافية (PMP / Agile) والتخطيط الاستراتيجي",
          title_en: "Professional Project Management (PMP / Agile) & Strategy",
          provider_ar: "جامعة الخرطوم — كلية الدراسات الإدارية",
          provider_en: "University of Khartoum — School of Management Studies",
          duration_ar: "3 أسابيع (36 ساعة)",
          duration_en: "3 Weeks (36 Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "إدارة المشاريع والتخطيط الاستراتيجي",
          skill_en: "Project Management & Strategic Planning",
          target_level: 4
        },
        {
          id: "crs-ba-2",
          specialization: "business_admin",
          title_ar: "إدارة سلاسل الإمداد والموانئ واللوجستيات",
          title_en: "Supply Chain, Port Logistics & Procurement Management",
          provider_ar: "جامعة البحر الأحمر — بورتسودان",
          provider_en: "Red Sea University — Port Sudan",
          duration_ar: "أسبوعان (24 ساعة)",
          duration_en: "2 Weeks (24 Hours)",
          state_ar: "البحر الأحمر",
          state_en: "Red Sea",
          skill_ar: "إدارة سلاسل الإمداد والمشتريات اللوجستية",
          skill_en: "Supply Chain & Logistics Procurement",
          target_level: 4
        },
        {
          id: "crs-ba-3",
          specialization: "business_admin",
          title_ar: "إدارة الموارد البشرية المبنية على الكفاءات ومؤشرات الأداء",
          title_en: "Competency-Based HR Management & Performance KPIs",
          provider_ar: "جامعة النيلين",
          provider_en: "Al-Neelain University",
          duration_ar: "أسبوعان",
          duration_en: "2 Weeks",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "إدارة الموارد البشرية واستقطاب الكفاءات",
          skill_en: "Human Resources & Talent Acquisition",
          target_level: 4
        }
      ],
      jobs: [
        {
          id: "vac-ba-1",
          specialization: "business_admin",
          title_ar: "منسق سلاسل إمداد ومشتريات لوجستية",
          title_en: "Supply Chain & Logistics Procurement Coordinator",
          org_ar: "شركة الإمداد اللوجستي والموانئ — بورتسودان",
          org_en: "Logistics & Port Supply Corp. — Port Sudan",
          sector_ar: "الإدارة والأعمال",
          sector_en: "Business & Management",
          state_ar: "البحر الأحمر",
          state_en: "Red Sea",
          required_skills: [
            { code: "BA-SCM", name_ar: "إدارة سلاسل الإمداد والمشتريات اللوجستية", name_en: "Supply Chain & Logistics Procurement", req_level: 4, weight: 0.50, is_mandatory: true, is_informal: false },
            { code: "BA-PM", name_ar: "إدارة المشاريع والتخطيط الاستراتيجي", name_en: "Project Management & Strategic Planning", req_level: 3, weight: 0.30, is_mandatory: true, is_informal: false },
            { code: "BA-KPI", name_ar: "تحليل مؤشرات الأداء والتقارير التنفيذية", name_en: "Business KPIs & Executive Reporting", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        },
        {
          id: "vac-ba-2",
          specialization: "business_admin",
          title_ar: "أخصائي موارد بشرية واستقطاب كفاءات",
          title_en: "HR & Talent Acquisition Specialist",
          org_ar: "مجموعة الأعمال الوطنية — الخرطوم",
          org_en: "National Business Group — Khartoum",
          sector_ar: "الإدارة والأعمال",
          sector_en: "Business & Management",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          required_skills: [
            { code: "BA-HR", name_ar: "إدارة الموارد البشرية واستقطاب الكفاءات", name_en: "Human Resources & Talent Acquisition", req_level: 4, weight: 0.50, is_mandatory: true, is_informal: false },
            { code: "BA-KPI", name_ar: "تحليل مؤشرات الأداء والتقارير التنفيذية", name_en: "Business KPIs & Executive Reporting", req_level: 3, weight: 0.30, is_mandatory: false, is_informal: false },
            { code: "BA-PM", name_ar: "إدارة المشاريع والتخطيط الاستراتيجي", name_en: "Project Management & Strategic Planning", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        },
        {
          id: "vac-ba-3",
          specialization: "business_admin",
          title_ar: "مدير عمليات ومشاريع تنموية",
          title_en: "Operations & Development Projects Manager",
          org_ar: "شبكة دعم المنشآت الصغيرة — كسلا",
          org_en: "SME Support Network — Kassala",
          sector_ar: "الإدارة والأعمال",
          sector_en: "Business & Management",
          state_ar: "كسلا",
          state_en: "Kassala",
          required_skills: [
            { code: "BA-PM", name_ar: "إدارة المشاريع والتخطيط الاستراتيجي", name_en: "Project Management & Strategic Planning", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: false },
            { code: "BA-SME", name_ar: "ريادة الأعمال وإدارة المنشآت الصغيرة", name_en: "Entrepreneurship & SME Operations", req_level: 4, weight: 0.35, is_mandatory: true, is_informal: true },
            { code: "BA-HR", name_ar: "إدارة الموارد البشرية واستقطاب الكفاءات", name_en: "Human Resources & Talent Acquisition", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        }
      ]
    },

    nursing_health: {
      practical: {
        id: "prac-nh-1",
        specialization: "nursing_health",
        title_ar: "التقييم العملي: الرعاية التمريضية والطوارئ ومكافحة العدوى",
        title_en: "Practical Competency Exam: Clinical Nursing, Emergency Triage & Infection Control",
        description_ar: "يقيس الممارسة السريرية السليمة في بروتوكولات مكافحة العدوى، فرز الطوارئ، قياس العلامات الحيوية، وإعطاء الأدوية الآمن.",
        description_en: "Evaluates clinical competency in infection control, emergency triage, vital signs assessment, and safe medication administration.",
        duration_min: 10,
        pass_mark: 60,
        questions: [
          {
            id: "nh-p1",
            prompt_ar: "ما الإجراء الأكثر فاعلية للوقاية من انتقال العدوى المرتبطة بالرعاية الصحية بين المرضى؟",
            prompt_en: "What is the single most effective measure to prevent healthcare-associated infections between patients?",
            options_ar: [
              "الالتزام الصارم بنظافة اليدين (Hand Hygiene) وفق اللحظات الخمس لمنظمة الصحة العالمية",
              "ارتداء نفس القفازات لجميع المرضى دون تغيير",
              "إغلاق نوافذ عنبر المرضى تماماً",
              "الاكتفاء بمسح الطاولات مرة واحدة أسبوعياً"
            ],
            options_en: [
              "Strict adherence to WHO Five Moments for Hand Hygiene",
              "Wearing the same pair of gloves across multiple patients",
              "Keeping ward windows sealed",
              "Wiping counters once per week"
            ],
            correct_index: 0
          },
          {
            id: "nh-p2",
            prompt_ar: "في بروتوكول فرز الطوارئ (ABCDE Assessment)، ما الحرف (A) الذي يُفحص أولاً؟",
            prompt_en: "In the emergency ABCDE primary survey, what does 'A' stand for and require assessing first?",
            options_ar: [
              "مجرى الهواء (Airway) والتأكد من خلوه من الانسداد مع حماية الفقرات العنقية",
              "فحص البطن (Abdomen)",
              "تاريخ الحساسية فقط (Allergy)",
              "سجل التطعيمات السنوية"
            ],
            options_en: [
              "Airway patency with cervical spine protection",
              "Abdominal palpation",
              "Allergy chart review only",
              "Annual immunization history"
            ],
            correct_index: 0
          },
          {
            id: "nh-p3",
            prompt_ar: "ما نطاق ضغط الدم الطبيعي تقريباً للشخص البالغ السليم في حالة الراحة؟",
            prompt_en: "What is the typical normal resting blood pressure benchmark for a healthy adult?",
            options_ar: [
              "حوالي 120/80 ملم زئبق",
              "200/120 ملم زئبق",
              "60/30 ملم زئبق",
              "175/110 ملم زئبق"
            ],
            options_en: [
              "Approximately 120/80 mmHg",
              "200/120 mmHg",
              "60/30 mmHg",
              "175/110 mmHg"
            ],
            correct_index: 0
          },
          {
            id: "nh-p4",
            prompt_ar: "أين يجب التخلص من الإبر والمشارط الطبية المستعملة مباشرة بعد الإجراء التمريضي؟",
            prompt_en: "Where must used needles and scalpels be disposed of immediately after a clinical procedure?",
            options_ar: [
              "في حاوية الأدوات الحادة المقاومة للثقب (Sharps Safety Box) دون إعادة تغطية الإبرة",
              "في سلة النفايات الورقية العادية",
              "بعد ثني الإبرة باليد",
              "في كيس بلاستيكي شفاف عادي"
            ],
            options_en: [
              "Directly into a puncture-resistant Sharps Container without recapping",
              "In general paper waste bins",
              "After bending the needle by hand",
              "In an ordinary clear plastic bag"
            ],
            correct_index: 0
          },
          {
            id: "nh-p5",
            prompt_ar: "قبل إعطاء أي دواء للمريض، ما قاعدة الحقوق الخمسة الأساسية (Five Rights)؟",
            prompt_en: "Before administering any medication, what are the core 'Five Rights' checked?",
            options_ar: [
              "المريض الصحيح، الدواء الصحيح، الجرعة الصحيحة، المسار الصحيح، والوقت الصحيح",
              "توقيع الحارس فقط",
              "لون العبوة الخارجي وسعرها",
              "اسم الصيدلي وتاريخ التوظيف"
            ],
            options_en: [
              "Right Patient, Right Drug, Right Dose, Right Route, and Right Time",
              "Security guard signature only",
              "Package color and price",
              "Pharmacist hire date"
            ],
            correct_index: 0
          }
        ]
      },
      attestation: {
        id: "att-nh-1",
        specialization: "nursing_health",
        badge_ar: "تزكية آلية — التمريض والعلوم الصحية",
        badge_en: "Automated Attestation — Nursing & Health Sciences",
        title_ar: "اختبار التزكية الآلية للرعاية الصحية والسلامة الحيوية",
        title_en: "Automated Attestation Exam for Clinical Nursing & Biosafety",
        description_ar: "يقيس التزام الكوادر الصحية بمعايير التعقيم، السجلات الطبية، والاستجابة الإسعافية.",
        description_en: "Verifies healthcare practitioners on sterilization standards, medical records, and emergency care.",
        duration_min: 8,
        pass_mark: 60,
        questions: [
          {
            id: "nh-a1",
            prompt_ar: "ما الطريقة القياسية لتعقيم الأدوات الجراحية المعدنية القابلة لإعادة الاستخدام؟",
            prompt_en: "What is the gold-standard method for sterilizing reusable heat-tolerant surgical instruments?",
            options_ar: [
              "البخار تحت الضغط في جهاز الأوتوكلاف (Autoclave)",
              "الغسل بالماء البارد والصابون فقط",
              "المسح بقطعة قماش جافة",
              "التعريض لأشعة الشمس فقط"
            ],
            options_en: [
              "Pressurized steam sterilization in an Autoclave",
              "Rinsing with cold tap water and soap only",
              "Wiping with a dry cloth",
              "Sunlight exposure only"
            ],
            correct_index: 0
          },
          {
            id: "nh-a2",
            prompt_ar: "عند الاشتباه في إصابة بالعمود الفقري لمريض حادث، ما الإجراء الإسعافي الصحيح؟",
            prompt_en: "When a trauma patient has a suspected spinal injury, what is the critical immediate precaution?",
            options_ar: [
              "تثبيت الرأس والرقبة في وضع محايد وعدم تحريك المصاب عشوائياً",
              "إجلاس المصاب فوراً وإعطاؤه ماءً",
              "سحبه من ذراعيه دون دعامة",
              "إجراء تمارين ثني للرقبة"
            ],
            options_en: [
              "Manual in-line stabilization of the head and neck without unnecessary movement",
              "Sitting the patient upright immediately",
              "Pulling the patient by the arms without a backboard",
              "Flexing the neck to check mobility"
            ],
            correct_index: 0
          },
          {
            id: "nh-a3",
            prompt_ar: "لماذا تُحفظ السجلات الطبية للمرضى بسرية تامة وفق الضوابط الصحية؟",
            prompt_en: "Why must patient Electronic Medical Records (EMR) be kept strictly confidential?",
            options_ar: [
              "لحماية خصوصية المريض وأخلاقيات المهنة والامتثال للقوانين الصحية",
              "لمنع الطبيب المعالج من قراءتها",
              "لتقليل حجم الورق فقط",
              "لإخفاء نتائج الفحوصات عن المريض نفسه"
            ],
            options_en: [
              "To uphold patient privacy, clinical ethics, and health data protection regulations",
              "To hide data from the attending physician",
              "Only to save paper",
              "To withhold lab results from the patient"
            ],
            correct_index: 0
          },
          {
            id: "nh-a4",
            prompt_ar: "ما العلامة السريرية التي تستدعي تدخلاً عاجلاً لارتفاع الحرارة وتشنجات الأطفال؟",
            prompt_en: "Which condition in a pediatric patient with high fever requires immediate emergency stabilization?",
            options_ar: [
              "حدوث تشنجات حرارية، صعوبة تنفس، أو تيبّس في الرقبة",
              "نوم الطفل بهدوء وتنفسه المنتظم",
              "شهية طبيعية لشرب السوائل",
              "درجة حرارة 36.8 درجة مئوية"
            ],
            options_en: [
              "Febrile seizures, respiratory distress, or neck stiffness",
              "Calm sleep with regular breathing",
              "Normal fluid intake",
              "Body temperature of 36.8°C"
            ],
            correct_index: 0
          },
          {
            id: "nh-a5",
            prompt_ar: "في الصحة العامة الميدانية، ما الهدف من الترصد الوبائي السريع؟",
            prompt_en: "In community public health, what is the goal of rapid epidemiological surveillance?",
            options_ar: [
              "الاكتشاف المبكر لتفشي الأمراض والاستجابة الوقائية لاحتوائها",
              "تأخير الإبلاغ عن الحالات حتى نهاية العام",
              "إيقاف حملات التطعيم الروتينية",
              "تخفيض مخزون اللقاحات"
            ],
            options_en: [
              "Early detection of disease outbreaks for timely preventive containment",
              "Delaying case reports until year-end",
              "Halting routine vaccination drives",
              "Reducing vaccine reserves"
            ],
            correct_index: 0
          }
        ]
      },
      courses: [
        {
          id: "crs-nh-1",
          specialization: "nursing_health",
          title_ar: "البرنامج التخصصي للبروتوكولات العلاجية والطوارئ السريرية",
          title_en: "Specialized Clinical Nursing & Emergency Triage Program",
          provider_ar: "جامعة الجزيرة — كلية الطب والعلوم الصحية",
          provider_en: "University of Gezira — Faculty of Medicine & Health Sciences",
          duration_ar: "3 أسابيع (45 ساعة)",
          duration_en: "3 Weeks (45 Hours)",
          state_ar: "الجزيرة",
          state_en: "Gezira",
          skill_ar: "الفرز الإسعافي وإدارة الطوارئ الطبية",
          skill_en: "Emergency Triage & First Aid Response",
          target_level: 4
        },
        {
          id: "crs-nh-2",
          specialization: "nursing_health",
          title_ar: "مكافحة العدوى والسلامة الحيوية في المنشآت الصحية",
          title_en: "Infection Control & Biosafety in Healthcare Facilities",
          provider_ar: "جامعة الخرطوم — مركز التدريب الصحي",
          provider_en: "University of Khartoum — Health Training Center",
          duration_ar: "أسبوعان (24 ساعة)",
          duration_en: "2 Weeks (24 Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "مكافحة العدوى والسلامة الحيوية والتعقيم",
          skill_en: "Infection Control, Sterilization & Biosafety",
          target_level: 4
        },
        {
          id: "crs-nh-3",
          specialization: "nursing_health",
          title_ar: "السجلات الطبية الرقمية والإحصاء الصحي",
          title_en: "Digital Medical Records (EMR) & Health Informatics",
          provider_ar: "جامعة شندي — كلية علوم التمريض",
          provider_en: "Shendi University — Faculty of Nursing Sciences",
          duration_ar: "أسبوعان",
          duration_en: "2 Weeks",
          state_ar: "نهر النيل",
          state_en: "River Nile",
          skill_ar: "إدارة السجلات الطبية الرقمية والإحصاء الصحي",
          skill_en: "Digital Medical Records & Health Informatics",
          target_level: 3
        }
      ],
      jobs: [
        {
          id: "vac-nh-1",
          specialization: "nursing_health",
          title_ar: "أخصائي تمريض عناية مكثفة وطوارئ طبية",
          title_en: "ICU & Emergency Triage Nursing Specialist",
          org_ar: "المؤسسة الوطنية للخدمات الطبية — ود مدني",
          org_en: "National Medical Services Corp. — Wad Madani",
          sector_ar: "الصحة والرعاية الطبية",
          sector_en: "Healthcare & Medical Services",
          state_ar: "الجزيرة",
          state_en: "Gezira",
          required_skills: [
            { code: "NH-CLIN", name_ar: "الرعاية التمريضية السريرية ومتابعة العلامات الحيوية", name_en: "Clinical Nursing & Vital Signs Monitoring", req_level: 4, weight: 0.40, is_mandatory: true, is_informal: false },
            { code: "NH-EMR", name_ar: "الفرز الإسعافي وإدارة الطوارئ الطبية", name_en: "Emergency Triage & First Aid Response", req_level: 4, weight: 0.35, is_mandatory: true, is_informal: false },
            { code: "NH-INF", name_ar: "مكافحة العدوى والسلامة الحيوية والتعقيم", name_en: "Infection Control, Sterilization & Biosafety", req_level: 3, weight: 0.25, is_mandatory: true, is_informal: false }
          ]
        },
        {
          id: "vac-nh-2",
          specialization: "nursing_health",
          title_ar: "منسق مكافحة العدوى والسلامة الحيوية",
          title_en: "Infection Control & Hospital Biosafety Coordinator",
          org_ar: "مستشفى بورتسودان التخصصي",
          org_en: "Port Sudan Specialized Hospital",
          sector_ar: "الصحة والرعاية الطبية",
          sector_en: "Healthcare & Medical Services",
          state_ar: "البحر الأحمر",
          state_en: "Red Sea",
          required_skills: [
            { code: "NH-INF", name_ar: "مكافحة العدوى والسلامة الحيوية والتعقيم", name_en: "Infection Control, Sterilization & Biosafety", req_level: 4, weight: 0.50, is_mandatory: true, is_informal: false },
            { code: "NH-REC", name_ar: "إدارة السجلات الطبية الرقمية والإحصاء الصحي", name_en: "Digital Medical Records & Health Informatics", req_level: 3, weight: 0.30, is_mandatory: false, is_informal: false },
            { code: "NH-PUB", name_ar: "صحة المجتمع والتوعية الوبائية الميدانية", name_en: "Community Health & Field Epidemiology", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        },
        {
          id: "vac-nh-3",
          specialization: "nursing_health",
          title_ar: "أخصائي صحة مجتمع وترصد وبائي ميداني",
          title_en: "Community Health & Field Epidemiology Officer",
          org_ar: "المركز الإقليمي للرعاية الأولية — كسلا",
          org_en: "Regional Primary Care Center — Kassala",
          sector_ar: "الصحة والرعاية الطبية",
          sector_en: "Healthcare & Medical Services",
          state_ar: "كسلا",
          state_en: "Kassala",
          required_skills: [
            { code: "NH-PUB", name_ar: "صحة المجتمع والتوعية الوبائية الميدانية", name_en: "Community Health & Field Epidemiology", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: false },
            { code: "NH-REC", name_ar: "إدارة السجلات الطبية الرقمية والإحصاء الصحي", name_en: "Digital Medical Records & Health Informatics", req_level: 3, weight: 0.30, is_mandatory: false, is_informal: false },
            { code: "NH-CLIN", name_ar: "الرعاية التمريضية السريرية ومتابعة العلامات الحيوية", name_en: "Clinical Nursing & Vital Signs Monitoring", req_level: 3, weight: 0.25, is_mandatory: false, is_informal: false }
          ]
        }
      ]
    },

    agriculture_food: {
      practical: {
        id: "prac-ag-1",
        specialization: "agriculture_food",
        title_ar: "التقييم العملي: نظم الري الحديث وإدارة المحاصيل وسلامة الغذاء",
        title_en: "Practical Competency Exam: Modern Irrigation, Agronomy & Food Safety (HACCP)",
        description_ar: "يقيس مهاراتك في كفاءة الري بالتنقيط، خصوبة التربة، نظام تحليل المخاطر HACCP، وتخزين المحاصيل.",
        description_en: "Evaluates hands-on competency in drip irrigation efficiency, soil salinity management, HACCP food safety, and post-harvest storage.",
        duration_min: 10,
        pass_mark: 60,
        questions: [
          {
            id: "ag-p1",
            prompt_ar: "لماذا يحقق الري بالتنقيط (Drip Irrigation) كفاءة أعلى من الري بالغمر في مشاريع السودان؟",
            prompt_en: "Why does Drip Irrigation achieve higher water-use efficiency than flood irrigation?",
            options_ar: [
              "لأنه يوصل الماء والمغذيات مباشرة لمنطقة الجذور مما يقلل الفاقد بالتبخر والجريان السطحي",
              "لأنه يغرق الحقل بالكامل يومياً",
              "لأنه يرفع ملوحة التربة السطحية بسرعة",
              "لأنه لا يحتاج لأي فلاتر تنقية"
            ],
            options_en: [
              "Delivering water and nutrients directly to the root zone minimizes evaporation and runoff loss",
              "Flooding the entire field daily",
              "Rapidly increasing surface soil salinity",
              "Requiring no filtration units"
            ],
            correct_index: 0
          },
          {
            id: "ag-p2",
            prompt_ar: "في سلامة الغذاء، ما المقصود بنظام HACCP؟",
            prompt_en: "In food technology and processing, what does HACCP stand for?",
            options_ar: [
              "تحليل المخاطر ونقاط التحكم الحرجة لضمان سلامة الغذاء من التلوث",
              "مقياس رطوبة التربة الزراعية فقط",
              "معيار تغليف الأسمدة الكيميائية",
              "جهاز حصاد الحبوب الآلي"
            ],
            options_en: [
              "Hazard Analysis and Critical Control Points to ensure food safety",
              "A soil moisture meter only",
              "Chemical fertilizer packaging standard",
              "Automated grain harvester"
            ],
            correct_index: 0
          },
          {
            id: "ag-p3",
            prompt_ar: "ما الفائدة الزراعية من تطبيق الدورة الزراعية (Crop Rotation) بإدخال البقوليات؟",
            prompt_en: "What is the key agronomic benefit of Crop Rotation with legumes?",
            options_ar: [
              "تثبيت النيتروجين طبيعياً في التربة وكسر دورة حياة الآفات والأمراض",
              "زيادة استهلاك المبيدات الحشرية",
              "تصلب التربة ومنع نفاذ المياه",
              "تقليل التنوع الحيوي للتربة"
            ],
            options_en: [
              "Natural nitrogen fixation in soil and breaking pest/disease cycles",
              "Increasing pesticide dependency",
              "Compacting soil to block water infiltration",
              "Reducing soil biodiversity"
            ],
            correct_index: 0
          },
          {
            id: "ag-p4",
            prompt_ar: "لتقليل الفاقد في الحبوب (الذرة والسمسم) بعد الحصاد، ما العامل الحاسم عند التخزين؟",
            prompt_en: "To prevent mold and aflatoxin loss in stored grains (sorghum/sesame), what parameter is critical?",
            options_ar: [
              "تجفيف الحبوب لنسبة رطوبة آمنة وضمان تهوية المستودع وحمايته من القوارض",
              "تخزين الحبوب رطبة في أكياس محكمة",
              "إضافة الماء للمخزن يومياً",
              "وضع الحبوب مباشرة على التربة الرطبة"
            ],
            options_en: [
              "Drying grains to safe moisture levels with dry, ventilated, pest-proof storage",
              "Sealing damp grains in airtight sacks",
              "Spraying water in the warehouse daily",
              "Stacking sacks directly on damp earth"
            ],
            correct_index: 0
          },
          {
            id: "ag-p5",
            prompt_ar: "ما وظيفة الفلاتر الرملية والشبكية في محطات ضخ الري الحديث؟",
            prompt_en: "What is the purpose of sand and screen filters in drip/sprinkler irrigation pump stations?",
            options_ar: [
              "منع انسداد النقاطات والرشاشات بالرمال والطحالب والشوائب",
              "رفع درجة حرارة المياه إلى الغليان",
              "تحويل المياه العذبة إلى مالحة",
              "زيادة ضغط البخار داخل المضخة"
            ],
            options_en: [
              "Preventing sand, algae, and debris from clogging emitters and nozzles",
              "Boiling irrigation water",
              "Increasing water salinity",
              "Building steam pressure inside the pump"
            ],
            correct_index: 0
          }
        ]
      },
      attestation: {
        id: "att-ag-1",
        specialization: "agriculture_food",
        badge_ar: "تزكية آلية — الهندسة الزراعية وتقنية الغذاء",
        badge_en: "Automated Attestation — Agricultural Engineering & Food Tech",
        title_ar: "اختبار التزكية الآلية للزراعة الذكية وتصنيع الغذاء",
        title_en: "Automated Attestation Exam for Smart Agriculture & Food Tech",
        description_ar: "يقيس المهارات التطبيقية للري، الصيانة الزراعية، وسلامة سلاسل الغذاء.",
        description_en: "Certifies applied expertise in irrigation engineering, agri-machinery, and food quality control.",
        duration_min: 8,
        pass_mark: 60,
        questions: [
          {
            id: "ag-a1",
            prompt_ar: "كيف يُفحص تملّح التربة الزراعية قبل الزراعة؟",
            prompt_en: "How is agricultural soil salinity quantitatively measured prior to planting?",
            options_ar: [
              "بقياس الموصلية الكهربائية (EC) لمستخلص التربة وضبط درجة الحموضة pH",
              "بلون الأوراق الجافة فقط",
              "بوزن الجرار الزراعي",
              "بسرعة الرياح"
            ],
            options_en: [
              "Measuring Electrical Conductivity (EC) of soil extract alongside soil pH",
              "Visual inspection of dry leaves only",
              "Weighing the tractor",
              "Measuring wind speed"
            ],
            correct_index: 0
          },
          {
            id: "ag-a2",
            prompt_ar: "في خطوط تصنيع الأغذية، ما المقصود بنقطة التحكم الحرجة (CCP) مثل البسترة؟",
            prompt_en: "In food processing, what defines a Critical Control Point (CCP) such as pasteurization?",
            options_ar: [
              "خطوة يمكن عندها السيطرة على خطر صحي غذائي أو القضاء عليه بدرجة حرارة وزمن محددين",
              "خطوة تغليف الفواتير الورقية",
              "لون شعار المصنع",
              "مساحة موقف الشاحنات"
            ],
            options_en: [
              "A step where control is applied to prevent or eliminate a food safety hazard via exact temp/time limits",
              "Paper invoice stapling",
              "Factory logo color",
              "Truck parking lot dimensions"
            ],
            correct_index: 0
          },
          {
            id: "ag-a3",
            prompt_ar: "ما الوقت الأنسب من اليوم لتشغيل أنظمة الري بالرش لتقليل الفاقد؟",
            prompt_en: "When is the optimal time of day to operate sprinkler irrigation to minimize evaporation loss?",
            options_ar: [
              "الصباح الباكر أو المساء عند انخفاض الحرارة وسرعة الرياح",
              "وقت الظهيرة عند ذروة الحرارة",
              "أثناء العواصف الترابية الشديدة",
              "بعد هطول أمطار غزيرة مباشرة"
            ],
            options_en: [
              "Early morning or evening when temperature and wind speed are low",
              "Midday peak heat",
              "During severe dust storms",
              "Immediately after heavy rainfall"
            ],
            correct_index: 0
          },
          {
            id: "ag-a4",
            prompt_ar: "في سلاسل التبريد للمنتجات الطازجة، ماذا يحدث عند انقطاع التبريد لساعات طويلة؟",
            prompt_en: "In fresh-produce cold chains, what is the consequence of breaking the cold chain for hours?",
            options_ar: [
              "تسارع النمو البكتيري وتدهور الجودة وانخفاض العمر التسويقي للمنتج",
              "زيادة القيمة الغذائية للمحصول",
              "تعقيم المنتج تلقائياً",
              "إطالة فترة الصلاحية"
            ],
            options_en: [
              "Rapid microbial growth, quality degradation, and shortened shelf life",
              "Increased nutritional value",
              "Automatic sterilization",
              "Extended shelf life"
            ],
            correct_index: 0
          },
          {
            id: "ag-a5",
            prompt_ar: "قبل تشغيل الجرار والمحراث في الحقل، ما فحص الصيانة اليومي الأساسي؟",
            prompt_en: "Before operating an agricultural tractor in the field, what is the basic daily pre-start check?",
            options_ar: [
              "فحص مستوى زيت المحرك ومبرد الرديتر وفلتر الهواء وضغط الإطارات",
              "تفريغ خزان الوقود تماماً",
              "فك فرامل العجلات الخلفية",
              "تجاهل تسربات الزيت"
            ],
            options_en: [
              "Checking engine oil, radiator coolant, air cleaner, and tire pressure",
              "Draining the fuel tank",
              "Disconnecting rear wheel brakes",
              "Ignoring hydraulic leaks"
            ],
            correct_index: 0
          }
        ]
      },
      courses: [
        {
          id: "crs-ag-1",
          specialization: "agriculture_food",
          title_ar: "تقنيات الري الحديث والزراعة الذكية مناخياً",
          title_en: "Modern Irrigation Engineering & Climate-Smart Agriculture",
          provider_ar: "جامعة القضارف — كلية العلوم الزراعية",
          provider_en: "University of Gedaref — Faculty of Agricultural Sciences",
          duration_ar: "3 أسابيع (36 ساعة)",
          duration_en: "3 Weeks (36 Hours)",
          state_ar: "القضارف",
          state_en: "Gedaref",
          skill_ar: "تصميم وتشغيل شبكات الري الحديث والمحوري",
          skill_en: "Modern Drip & Pivot Irrigation Engineering",
          target_level: 4
        },
        {
          id: "crs-ag-2",
          specialization: "agriculture_food",
          title_ar: "سلامة وتصنيع الأغذية وضبط الجودة (HACCP / ISO 22000)",
          title_en: "Food Processing Safety & Quality Control (HACCP / ISO 22000)",
          provider_ar: "جامعة الجزيرة — كلية العلوم الزراعية",
          provider_en: "University of Gezira — Faculty of Agricultural Sciences",
          duration_ar: "أسبوعان (28 ساعة)",
          duration_en: "2 Weeks (28 Hours)",
          state_ar: "الجزيرة",
          state_en: "Gezira",
          skill_ar: "سلامة وتصنيع الأغذية ونظام الهاسب (HACCP)",
          skill_en: "Food Processing Safety & HACCP Quality Control",
          target_level: 4
        },
        {
          id: "crs-ag-3",
          specialization: "agriculture_food",
          title_ar: "إدارة سلاسل التبريد وتقليل فاقد ما بعد الحصاد",
          title_en: "Cold Chain Logistics & Post-Harvest Management",
          provider_ar: "جامعة كسلا",
          provider_en: "University of Kassala",
          duration_ar: "أسبوعان",
          duration_en: "2 Weeks",
          state_ar: "كسلا",
          state_en: "Kassala",
          skill_ar: "سلاسل التبريد وتقليل الفاقد بعد الحصاد",
          skill_en: "Cold Chains & Post-Harvest Loss Reduction",
          target_level: 3
        }
      ],
      jobs: [
        {
          id: "vac-ag-1",
          specialization: "agriculture_food",
          title_ar: "مهندس زراعي ونظم ري حديث (مشروع الجزيرة والقاش)",
          title_en: "Agricultural & Smart Irrigation Engineer",
          org_ar: "مشروع الجزيرة والقاش للتنمية الزراعية المستدامة",
          org_en: "Gezira & Gash Sustainable Agricultural Development Project",
          sector_ar: "الزراعة والأمن الغذائي",
          sector_en: "Agriculture & Food Security",
          state_ar: "الجزيرة",
          state_en: "Gezira",
          required_skills: [
            { code: "AG-IRR", name_ar: "تصميم وتشغيل شبكات الري الحديث والمحوري", name_en: "Modern Drip & Pivot Irrigation Engineering", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: false },
            { code: "AG-CRP", name_ar: "إدارة المحاصيل وخصوبة التربة والزراعة الذكية", name_en: "Crop Production, Soil Health & Climate-Smart Farming", req_level: 4, weight: 0.35, is_mandatory: true, is_informal: true },
            { code: "AG-MCH", name_ar: "تشغيل وصيانة الآليات والمعدات الزراعية", name_en: "Agricultural Machinery Operation & Maintenance", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: true }
          ]
        },
        {
          id: "vac-ag-2",
          specialization: "agriculture_food",
          title_ar: "أخصائي جودة وسلامة غذائية (HACCP)",
          title_en: "Food Quality Assurance & HACCP Specialist",
          org_ar: "شركة الصادرات الزراعية والغذائية — القضارف",
          org_en: "Agri-Food Exports Company — Gedaref",
          sector_ar: "الزراعة والأمن الغذائي",
          sector_en: "Agriculture & Food Security",
          state_ar: "القضارف",
          state_en: "Gedaref",
          required_skills: [
            { code: "AG-FQC", name_ar: "سلامة وتصنيع الأغذية ونظام الهاسب (HACCP)", name_en: "Food Processing Safety & HACCP Quality Control", req_level: 4, weight: 0.50, is_mandatory: true, is_informal: false },
            { code: "AG-CLD", name_ar: "سلاسل التبريد وتقليل الفاقد بعد الحصاد", name_en: "Cold Chains & Post-Harvest Loss Reduction", req_level: 3, weight: 0.30, is_mandatory: true, is_informal: false },
            { code: "AG-CRP", name_ar: "إدارة المحاصيل وخصوبة التربة والزراعة الذكية", name_en: "Crop Production, Soil Health & Climate-Smart Farming", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: true }
          ]
        },
        {
          id: "vac-ag-3",
          specialization: "agriculture_food",
          title_ar: "مشرف ميكنة زراعية ومخازن حصاد",
          title_en: "Agri-Machinery & Harvest Storage Supervisor",
          org_ar: "اتحاد المزارعين الإنتاجي — كردفان",
          org_en: "Productive Farmers Union — Kordofan",
          sector_ar: "الزراعة والأمن الغذائي",
          sector_en: "Agriculture & Food Security",
          state_ar: "شمال كردفان",
          state_en: "North Kordofan",
          required_skills: [
            { code: "AG-MCH", name_ar: "تشغيل وصيانة الآليات والمعدات الزراعية", name_en: "Agricultural Machinery Operation & Maintenance", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: true },
            { code: "AG-CLD", name_ar: "سلاسل التبريد وتقليل الفاقد بعد الحصاد", name_en: "Cold Chains & Post-Harvest Loss Reduction", req_level: 3, weight: 0.35, is_mandatory: true, is_informal: false },
            { code: "AG-IRR", name_ar: "تصميم وتشغيل شبكات الري الحديث والمحوري", name_en: "Modern Drip & Pivot Irrigation Engineering", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        }
      ]
    },

    solar_renewable: {
      practical: {
        id: "prac-sr-1",
        specialization: "solar_renewable",
        title_ar: "التقييم العملي: تصميم المنظومات الشمسية والإنفرترات وتخزين البطاريات",
        title_en: "Practical Competency Exam: Solar PV Sizing, Hybrid Inverters & BMS Storage",
        description_ar: "يقيس مهاراتك العملية في توجيه الألواح الشمسية بالسودان، منظمات MPPT، حماية التيار المستمر، وحساب البطاريات.",
        description_en: "Evaluates practical mastery of PV tilt/orientation in Sudan, MPPT controllers, DC surge protection, and battery bank sizing.",
        duration_min: 10,
        pass_mark: 60,
        questions: [
          {
            id: "sr-p1",
            prompt_ar: "لتحقيق أقصى كفاءة للألواح الشمسية الثابتة في السودان، ما اتجاه التوجيه الصحيح؟",
            prompt_en: "To maximize annual yield for fixed solar PV arrays in Sudan, what is the optimal orientation?",
            options_ar: [
              "نحو الشمال الجغرافي بزاوية 70 درجة",
              "باتجاه الجنوب الجغرافي بزاوية ميل تقارب خط العرض (15°–18°)",
              "أفقياً تماماً لتجميع الغبار",
              "باتجاه الغرب بزاوية 60 درجة"
            ],
            options_en: [
              "Facing north at 70 degrees",
              "Facing true south at a tilt angle matching Sudan's latitude (15°–18°)",
              "Completely flat to collect dust",
              "Facing west at 60 degrees"
            ],
            correct_index: 1
          },
          {
            id: "sr-p2",
            prompt_ar: "ما وظيفة تقنية تتبع نقطة القدرة القصوى (MPPT) في منظمات الشحن والإنفرترات؟",
            prompt_en: "What is the role of MPPT (Maximum Power Point Tracking) in a solar charge controller or inverter?",
            options_ar: [
              "تعديل نقطة التشغيل كهربائياً باستمرار لاستخلاص أقصى طاقة ممكنة من الألواح رغم تغير الإشعاع والحرارة",
              "فصل البطاريات عند الشروق",
              "تغيير اتجاه الشمس ميكانيكياً",
              "زيادة استهلاك الأحمال المنزلية"
            ],
            options_en: [
              "Continuously matching array voltage/current to extract maximum possible power as irradiance & temperature vary",
              "Disconnecting batteries at sunrise",
              "Rotating the sun mechanically",
              "Increasing household load consumption"
            ],
            correct_index: 0
          },
          {
            id: "sr-p3",
            prompt_ar: "لماذا يُفضّل توصيل قواطع حماية التيار المستمر (DC MCB) ومانعات الصواعق (SPD) على خط الألواح؟",
            prompt_en: "Why must dedicated DC circuit breakers (DC MCB) and Surge Protection Devices (SPD) be installed on PV strings?",
            options_ar: [
              "لأن قوس التيار المستمر (DC Arc) يصعب إطفاؤه بقواطع التيار المتردد AC، وتحمي الـ SPD من الصواعق",
              "لتجميل شكل لوحة الكهرباء",
              "لرفع جهد الألواح فوق حد الإنفرتر",
              "لإلغاء الحاجة للتأريض"
            ],
            options_en: [
              "DC arcs cannot be safely quenched by AC breakers, and DC SPDs protect inverters from lightning surges",
              "For decorative cabinet layout",
              "To boost PV voltage beyond inverter limits",
              "To eliminate earthing"
            ],
            correct_index: 0
          },
          {
            id: "sr-p4",
            prompt_ar: "عند توصيل بطاريتين 12V بسعة 200Ah على التوالي (Series) للحصول على نظام 24V، ما السعة الناتجة؟",
            prompt_en: "When wiring two 12V 200Ah batteries in Series to build a 24V bank, what is the resulting capacity?",
            options_ar: [
              "24 فولت وبسعة 200 أمبير-ساعة (4.8 كيلوواط ساعة إجمالاً)",
              "12 فولت وبسعة 400 أمبير-ساعة",
              "24 فولت وبسعة 400 أمبير-ساعة",
              "48 فولت وبسعة 100 أمبير-ساعة"
            ],
            options_en: [
              "24V at 200Ah (4.8 kWh total nominal energy)",
              "12V at 400Ah",
              "24V at 400Ah",
              "48V at 100Ah"
            ],
            correct_index: 0
          },
          {
            id: "sr-p5",
            prompt_ar: "ماذا يحدث لجهد الدائرة المفتوحة (Voc) للألواح الشمسية عند ربط 6 ألواح على التوالي؟",
            prompt_en: "What happens to total Open-Circuit Voltage (Voc) when 6 identical solar panels are wired in Series?",
            options_ar: [
              "يُضرب جهد اللوح الواحد في 6 ويبقى التيار ثابتاً (ويجب ألا يتجاوز حد MPPT للإنفرتر)",
              "ينخفض الجهد إلى السدس",
              "يتضاعف التيار ست مرات",
              "يصبح الجهد صفراً"
            ],
            options_en: [
              "Single-panel Voc multiplies by 6 while current remains unchanged (must stay below inverter max PV Voc)",
              "Voltage drops to one-sixth",
              "Current multiplies by 6",
              "Voltage becomes zero"
            ],
            correct_index: 0
          }
        ]
      },
      attestation: {
        id: "att-sr-1",
        specialization: "solar_renewable",
        badge_ar: "تزكية آلية — الطاقة الشمسية والمتجددة",
        badge_en: "Automated Attestation — Solar & Renewable Energy",
        title_ar: "اختبار التزكية الآلية لمنظومات الطاقة الشمسية والري الشمسي",
        title_en: "Automated Attestation Exam for Solar PV & Pumping Systems",
        description_ar: "يقيس كفاءة التركيب والصيانة لبطاريات الليثيوم BMS، الإنفرترات الهجينة، ومضخات الري الشمسية.",
        description_en: "Certifies practical skills in Lithium BMS storage, hybrid inverters, and solar water pumping.",
        duration_min: 8,
        pass_mark: 60,
        questions: [
          {
            id: "sr-a1",
            prompt_ar: "ما وظيفة نظام إدارة البطارية (BMS) في بطاريات فوسفات حديد الليثيوم (LiFePO4)؟",
            prompt_en: "What is the critical function of a Battery Management System (BMS) in LiFePO4 solar banks?",
            options_ar: [
              "موازنة الخلايا وحمايتها من الشحن الزائد والتفريغ العميق وارتفاع الحرارة",
              "تنظيف الألواح الشمسية من الأتربة",
              "تحويل الطاقة الشمسية إلى مياه",
              "إلغاء عمل الإنفرتر الهجين"
            ],
            options_en: [
              "Cell balancing and protecting against overcharge, over-discharge, overcurrent, and thermal extremes",
              "Cleaning dust off solar panels",
              "Converting sunlight directly into water",
              "Bypassing the hybrid inverter"
            ],
            correct_index: 0
          },
          {
            id: "sr-a2",
            prompt_ar: "لماذا يؤثر التظليل الجزئي (Partial Shading) على لوح واحد في سلسلة متصلة على التوالي على إنتاج كامل السلسلة؟",
            prompt_en: "Why does partial shading of a single panel in a series string sharply reduce the whole string's output?",
            options_ar: [
              "لأن التيار في التوصيل على التوالي يتحدد بأضعف خلية ما لم تتدخل ثنائيات التمرير (Bypass Diodes)",
              "لأن اللوح المظلل يضاعف الجهد",
              "لأن الإنفرتر يغلق عند وجود أي ظل",
              "لأن الألواح تفقد التوصيل الأرضي"
            ],
            options_en: [
              "Series current is bottlenecked by the lowest-producing cell unless bypass diodes isolate it",
              "Shading doubles string voltage",
              "Inverters permanently shut off under clouds",
              "Panels lose earthing"
            ],
            correct_index: 0
          },
          {
            id: "sr-a3",
            prompt_ar: "في منظومات ضخ المياه بالطاقة الشمسية (Solar Pumping)، ما وظيفة حساس مستوى الماء الجاف (Dry-Run Sensor)؟",
            prompt_en: "In a solar water pumping installation, what does the Dry-Run Sensor protect against?",
            options_ar: [
              "إيقاف المضخة الغاطسة تلقائياً عند انخفاض منسوب البئر لمنع احتراقها",
              "زيادة سرعة الرياح على الألواح",
              "تفريغ البطاريات ليلاً",
              "قياس ملوحة التربة"
            ],
            options_en: [
              "Automatically stopping the submersible pump when borehole water drops below intake to prevent burnout",
              "Measuring wind load on panels",
              "Discharging batteries overnight",
              "Testing soil salinity"
            ],
            correct_index: 0
          },
          {
            id: "sr-a4",
            prompt_ar: "ما أثر ارتفاع درجة حرارة الخلية الشمسية (أعلى من 25°C) في المناخ الحار بالسودان؟",
            prompt_en: "How does elevated solar cell temperature (above 25°C STC) affect PV panel output in hot Sudanese climates?",
            options_ar: [
              "ينخفض جهد اللوح وتقل القدرة الخارجة قليلاً لذا يجب مراعاة معامل الحرارة والتهوية أسفل الألواح",
              "ترتفع كفاءة اللوح إلى 100%",
              "يتحول التيار إلى متردد",
              "لا يتأثر الأداء بأي درجة حرارة"
            ],
            options_en: [
              "Open-circuit voltage and power output decrease slightly, requiring airflow clearance and temperature derating",
              "Panel efficiency reaches 100%",
              "DC converts to AC inside the cell",
              "Temperature has zero effect"
            ],
            correct_index: 0
          },
          {
            id: "sr-a5",
            prompt_ar: "عند اختيار مقطع كابل التيار المستمر (DC Cable) بين الألواح والإنفرتر، ما المعيار الهندسي الأهم؟",
            prompt_en: "When sizing DC cables between the PV array and inverter, what engineering limit is checked alongside ampacity?",
            options_ar: [
              "هبوط الجهد (Voltage Drop) بحيث يبقى ضمن 1%–3% لتفادي فقدان الطاقة",
              "لون غلاف الكابل فقط",
              "سعر البطاريات الاحتياطية",
              "عدد المصابيح في المبنى"
            ],
            options_en: [
              "Keeping Voltage Drop within 1%–3% to avoid power loss and overheating",
              "Jacket color only",
              "Spare battery price",
              "Number of indoor lamps"
            ],
            correct_index: 0
          }
        ]
      },
      courses: [
        {
          id: "crs-sr-1",
          specialization: "solar_renewable",
          title_ar: "تصميم وتركيب منظومات الطاقة الشمسية والري الحديث",
          title_en: "Solar PV Systems & Modern Solar Irrigation Design",
          provider_ar: "جامعة كسلا — مركز دراسات الطاقة المتجددة",
          provider_en: "University of Kassala — Renewable Energy Studies Center",
          duration_ar: "3 أسابيع (40 ساعة)",
          duration_en: "3 Weeks (40 Hours)",
          state_ar: "كسلا",
          state_en: "Kassala",
          skill_ar: "حساب الأحمال وتصميم منظومات الألواح الشمسية (PV)",
          skill_en: "Load Sizing & Solar PV Array Design",
          target_level: 4
        },
        {
          id: "crs-sr-2",
          specialization: "solar_renewable",
          title_ar: "برمجة الإنفرترات الهجينة وأنظمة بطاريات الليثيوم (BMS)",
          title_en: "Hybrid Inverters & Lithium Battery Storage (BMS) Engineering",
          provider_ar: "جامعة السودان للعلوم والتكنولوجيا (SUST)",
          provider_en: "Sudan University of Science and Technology (SUST)",
          duration_ar: "أسبوعان (30 ساعة)",
          duration_en: "2 Weeks (30 Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "تركيب وبرمجة الإنفرترات الهجينة ومنظمات MPPT",
          skill_en: "Hybrid Inverter & MPPT Controller Setup",
          target_level: 4
        },
        {
          id: "crs-sr-3",
          specialization: "solar_renewable",
          title_ar: "تشغيل وصيانة مضخات المياه بالطاقة الشمسية",
          title_en: "Solar Water Pumping Systems Operation & Maintenance",
          provider_ar: "جامعة دنقلا — الولاية الشمالية",
          provider_en: "University of Dongola — Northern State",
          duration_ar: "أسبوعان",
          duration_en: "2 Weeks",
          state_ar: "الشمالية",
          state_en: "Northern",
          skill_ar: "منظومات ضخ المياه بالطاقة الشمسية للري",
          skill_en: "Solar-Powered Water Pumping Systems",
          target_level: 4
        }
      ],
      jobs: [
        {
          id: "vac-sr-1",
          specialization: "solar_renewable",
          title_ar: "مهندس / فني منظومات طاقة شمسية وري حديث",
          title_en: "Solar PV & Agricultural Pumping Engineer",
          org_ar: "مشروع الطاقة الزراعية المستدامة — كسلا",
          org_en: "Sustainable Agricultural Energy Project — Kassala",
          sector_ar: "الطاقة المتجددة",
          sector_en: "Renewable & Solar Energy",
          state_ar: "كسلا",
          state_en: "Kassala",
          required_skills: [
            { code: "SR-PV", name_ar: "حساب الأحمال وتصميم منظومات الألواح الشمسية (PV)", name_en: "Load Sizing & Solar PV Array Design", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: false },
            { code: "SR-PMP", name_ar: "منظومات ضخ المياه بالطاقة الشمسية للري", name_en: "Solar-Powered Water Pumping Systems", req_level: 4, weight: 0.35, is_mandatory: true, is_informal: true },
            { code: "SR-GRD", name_ar: "الحماية من الصواعق والتأريض وسلامة التيار المستمر", name_en: "DC Protection, Earthing & Lightning Arrestors", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        },
        {
          id: "vac-sr-2",
          specialization: "solar_renewable",
          title_ar: "أخصائي إنفرترات هجينة وشبكات شمسية معزولة (Microgrids)",
          title_en: "Hybrid Inverter & Solar Microgrid Specialist",
          org_ar: "شركة النور للطاقة النظيفة — الشمالية",
          org_en: "Al-Noor Clean Energy Co. — Northern State",
          sector_ar: "الطاقة المتجددة",
          sector_en: "Renewable & Solar Energy",
          state_ar: "الشمالية",
          state_en: "Northern",
          required_skills: [
            { code: "SR-INV", name_ar: "تركيب وبرمجة الإنفرترات الهجينة ومنظمات MPPT", name_en: "Hybrid Inverter & MPPT Controller Setup", req_level: 4, weight: 0.45, is_mandatory: true, is_informal: true },
            { code: "SR-BAT", name_ar: "أنظمة تخزين البطاريات وإدارة الطاقة (BMS)", name_en: "Battery Storage Banks & BMS Maintenance", req_level: 4, weight: 0.35, is_mandatory: true, is_informal: true },
            { code: "SR-GRD", name_ar: "الحماية من الصواعق والتأريض وسلامة التيار المستمر", name_en: "DC Protection, Earthing & Lightning Arrestors", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: false }
          ]
        },
        {
          id: "vac-sr-3",
          specialization: "solar_renewable",
          title_ar: "مهندس تدقيق وسلامة محطات شمسية تجارية",
          title_en: "Commercial Solar Plant Safety & Commissioning Engineer",
          org_ar: "شركة السودان للطاقة والتعدين",
          org_en: "Sudan Energy & Mining Co.",
          sector_ar: "الطاقة المتجددة",
          sector_en: "Renewable & Solar Energy",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          required_skills: [
            { code: "SR-GRD", name_ar: "الحماية من الصواعق والتأريض وسلامة التيار المستمر", name_en: "DC Protection, Earthing & Lightning Arrestors", req_level: 4, weight: 0.40, is_mandatory: true, is_informal: false },
            { code: "SR-PV", name_ar: "حساب الأحمال وتصميم منظومات الألواح الشمسية (PV)", name_en: "Load Sizing & Solar PV Array Design", req_level: 4, weight: 0.40, is_mandatory: true, is_informal: false },
            { code: "SR-BAT", name_ar: "أنظمة تخزين البطاريات وإدارة الطاقة (BMS)", name_en: "Battery Storage Banks & BMS Maintenance", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: true }
          ]
        }
      ]
    },

    vocational_crafts: {
      practical: {
        id: "prac-vc-1",
        specialization: "vocational_crafts",
        title_ar: "التقييم العملي: السباكة الحديثة واللحام وصيانة المركبات والحرف الميدانية",
        title_en: "Practical Competency Exam: Plumbing, Welding, Automotive & Skilled Crafts",
        description_ar: "تقييم ميداني عملي لاختبار ضغط شبكات المياه PPR، جودة اللحام القوسي، تشخيص المركبات، والتمديدات الحرفية.",
        description_en: "Hands-on trade exam covering PPR hydrostatic testing, arc welding quality, vehicle diagnostics, and craft wiring.",
        duration_min: 10,
        pass_mark: 60,
        questions: [
          {
            id: "vc-p1",
            prompt_ar: "كيف يتم التحقق هندسياً من سلامة شبكة أنابيب المياه الحرارية (PPR) قبل التغطية بالبلاط؟",
            prompt_en: "How is a concealed PPR hot/cold plumbing pipe network verified before tiling?",
            options_ar: [
              "بفتح الصنبور لبضع ثوانٍ فقط",
              "بإجراء اختبار ضغط هيدروستاتيكي عند 1.5 ضعف ضغط التشغيل ومراقبة ثبات المؤشر",
              "بطلاء الأنابيب بالأسمنت قبل التجربة",
              "بضخ هواء ساخن دون مقياس"
            ],
            options_en: [
              "Opening a tap for a few seconds only",
              "Performing a hydrostatic pressure test at 1.5x operating pressure and monitoring gauge stability",
              "Covering pipes with mortar before testing",
              "Blowing hot air without a pressure gauge"
            ],
            correct_index: 1
          },
          {
            id: "vc-p2",
            prompt_ar: "ما السبب الرئيسي لظهور المسامية الغازية (Porosity) في خط اللحام القوسي؟",
            prompt_en: "What is the primary cause of gas porosity defects in an arc welding bead?",
            options_ar: [
              "رطوبة أسلاك اللحام أو تلوث سطح المعدن بالزيوت والصدأ",
              "تنظيف المعدن جيداً بالفرشاة السلكية قبل اللحام",
              "ارتداء خوذة اللحام الواقية",
              "استخدام تيار مستقر ومناسب"
            ],
            options_en: [
              "Damp electrodes or oil/rust/moisture contamination on the base metal surface",
              "Cleaning the metal thoroughly with a wire brush beforehand",
              "Wearing an auto-darkening welding helmet",
              "Using a steady, properly rated amperage"
            ],
            correct_index: 0
          },
          {
            id: "vc-p3",
            prompt_ar: "عند لحام أنابيب PPR بماكينة اللحام الحراري، ماذا يحدث إذا ارتفعت حرارة الماكينة أو طالت مدة التسخين؟",
            prompt_en: "When heat-fusing PPR pipes, what happens if the heating time or temperature is excessive?",
            options_ar: [
              "انصهار زائد يضيق القطر الداخلي للأنبوب وقد يسد مجرى المياه",
              "زيادة تدفق المياه داخل الأنبوب",
              "تحول الأنبوب إلى معدن صلب",
              "لا يؤثر ذلك على الوصلة مطلقاً"
            ],
            options_en: [
              "Over-melting pushes plastic inward, restricting bore diameter and water flow",
              "Water flow rate increases",
              "The pipe turns into solid steel",
              "No effect on the joint"
            ],
            correct_index: 0
          },
          {
            id: "vc-p4",
            prompt_ar: "في صيانة المركبات، ما وظيفة جهاز الفحص التشخيصي (OBD-II Scanner)؟",
            prompt_en: "In automotive repair, what is the primary purpose of an OBD-II diagnostic scanner?",
            options_ar: [
              "قراءة أكواد الأعطال (DTCs) وبيانات الحساسات الحية من كمبيوتر المركبة لتحديد الخلل بدقة",
              "تغيير زيت المحرك آلياً",
              "نفخ الإطارات بالهواء",
              "طلاء هيكل المركبة"
            ],
            options_en: [
              "Reading Diagnostic Trouble Codes (DTCs) and live sensor telemetry from the vehicle ECU",
              "Changing engine oil automatically",
              "Inflating tires",
              "Spray-painting vehicle bodywork"
            ],
            correct_index: 0
          },
          {
            id: "vc-p5",
            prompt_ar: "في التمديدات الكهربائية المنزلية، أين يجب ربط مفتاح الإنارة (Switch) دائماً؟",
            prompt_en: "In residential building wiring, on which conductor must a wall light switch always be wired?",
            options_ar: [
              "على السلك الحي الحار (Live / Phase) لقطع الجهد عن المصباح عند إطفائه",
              "على سلك التأريض الأخضر والأصفر",
              "على سلك التعادل (Neutral) مع ترك الحي متصلاً",
              "توصيل السلكين معاً مباشرة"
            ],
            options_en: [
              "On the Live (Phase) conductor so the fixture is de-energized when switched off",
              "On the green/yellow Earth wire",
              "On the Neutral wire while leaving Live connected",
              "Shorting both wires together"
            ],
            correct_index: 0
          }
        ]
      },
      attestation: {
        id: "att-vc-1",
        specialization: "vocational_crafts",
        badge_ar: "تزكية آلية — الحرف المهنية والتقنية التطبيقية",
        badge_en: "Automated Attestation — Vocational Skilled Crafts",
        title_ar: "اختبار التزكية الآلية للحرفيين وممارسي الورش الميدانية",
        title_en: "Automated Attestation Exam for Vocational Craftsmen & Field Trades",
        description_ar: "تقييم مخصص لأصحاب الخبرة الميدانية في السباكة واللحام والميكانيكا الخفيفة والنجارة.",
        description_en: "Tailored trade attestation for field practitioners in plumbing, welding, automotive repair, and carpentry.",
        duration_min: 8,
        pass_mark: 60,
        questions: [
          {
            id: "vc-a1",
            prompt_ar: "عند استخدام صاروخ الجلخ والقطع (Angle Grinder) في الورشة، ما معدات الوقاية الإلزامية؟",
            prompt_en: "When operating an Angle Grinder in a metal workshop, what PPE is mandatory?",
            options_ar: [
              "نظارة حماية وواقي وجه كامل وقفازات وسماعات أذن مع إبقاء واقي القرص",
              "العمل بدون واقي القرص والنظارات",
              "ارتداء ملابس فضفاضة متدلية",
              "نزع مقبض التثبيت الجانبي"
            ],
            options_en: [
              "Safety goggles/face shield, gloves, ear protection, and keeping the wheel guard installed",
              "Removing the wheel guard and goggles",
              "Wearing loose hanging sleeves",
              "Removing the side handle"
            ],
            correct_index: 0
          },
          {
            id: "vc-a2",
            prompt_ar: "ما فائدة تركيب «السيفون» (P-Trap / U-Bend) أسفل أحواض الغسيل في شبكات الصرف؟",
            prompt_en: "What is the purpose of a P-Trap water seal installed beneath sinks in plumbing drainage?",
            options_ar: [
              "حجز كمية ماء تمنع ارتداد الغازات والروائح الكريهة من شبكة الصرف إلى داخل المبنى",
              "تسخين المياه قبل تصريفها",
              "زيادة ضغط المياه الصاعدة",
              "تصفية الرمل من مياه الشرب"
            ],
            options_en: [
              "Holding a water seal that blocks sewer gases and odors from entering the building",
              "Heating wastewater",
              "Boosting supply water pressure",
              "Filtering drinking water"
            ],
            correct_index: 0
          },
          {
            id: "vc-a3",
            prompt_ar: "في أعمال اللحام، كيف يؤثر انخفاض تيار اللحام (Amperage) عن الحد المطلوب على الوصلة؟",
            prompt_en: "In arc welding, what defect typically results from setting welding amperage too low?",
            options_ar: [
              "ضعف التغلغل (Lack of Fusion / Penetration) والتصاق سلك اللحام بالمعدن",
              "ثقب الصفيحة الرقيقة من شدة الحرارة",
              "زيادة عرض خط اللحام بشكل مثالي",
              "إزالة الخبث تلقائياً"
            ],
            options_en: [
              "Poor penetration/fusion and electrode sticking to the workpiece",
              "Burn-through from excessive heat",
              "Ideal bead width",
              "Automatic slag removal"
            ],
            correct_index: 0
          },
          {
            id: "vc-a4",
            prompt_ar: "ما العلامة الشائعة لتآكل بطانات الفرامل (Brake Pads) في المركبة؟",
            prompt_en: "What is a common warning symptom of severely worn brake pads in a vehicle?",
            options_ar: [
              "صوت احتكاك معدني حاد عند الكبح وزيادة مسافة التوقف",
              "تحسن إضاءة المصابيح الأمامية",
              "انخفاض استهلاك الوقود",
              "تبريد المقصورة تلقائياً"
            ],
            options_en: [
              "Metallic squealing/grinding noise when braking and longer stopping distance",
              "Brighter headlights",
              "Lower fuel consumption",
              "Cooler cabin air"
            ],
            correct_index: 0
          },
          {
            id: "vc-a5",
            prompt_ar: "عند أخذ قياسات تركيب أبواب ونوافذ الألمنيوم، كيف تضمن استقامة الإطار (Plumb & Level)؟",
            prompt_en: "When installing aluminum door and window frames, how do you verify the frame is square and plumb?",
            options_ar: [
              "باستخدام ميزان الماء (Spirit Level) وقياس تطابق القطرين (Diagonal Check)",
              "بالتقدير بالعين المجردة فقط",
              "بتثبيت جهة واحدة بالمسامير دون قياس",
              "بتقليص حجم الزجاج أولاً"
            ],
            options_en: [
              "Using a spirit level and verifying equal diagonal measurements corner-to-corner",
              "Eyeballing without tools",
              "Anchoring one side blindly",
              "Cutting glass undersized"
            ],
            correct_index: 0
          }
        ]
      },
      courses: [
        {
          id: "crs-vc-1",
          specialization: "vocational_crafts",
          title_ar: "دورة تمديدات السباكة الحديثة (PPR) واختبار ضغط الشبكات",
          title_en: "Modern PPR Plumbing & Hydrostatic Network Testing",
          provider_ar: "مركز التدريب المهني — ود مدني",
          provider_en: "Vocational Training Center — Wad Madani",
          duration_ar: "أسبوعان (30 ساعة عملية)",
          duration_en: "2 Weeks (30 Practical Hours)",
          state_ar: "الجزيرة",
          state_en: "Gezira",
          skill_ar: "السباكة والتمديدات الحرارية واختبار الشبكات (PPR)",
          skill_en: "Plumbing, PPR Piping & Hydrostatic Testing",
          target_level: 4
        },
        {
          id: "crs-vc-2",
          specialization: "vocational_crafts",
          title_ar: "دورة اللحام القوسي وتشكيل الهياكل المعدنية (SMAW / TIG)",
          title_en: "Arc/TIG Welding & Metal Fabrication Certification",
          provider_ar: "مركز التدريب المهني والحرفي — كسلا",
          provider_en: "Vocational & Craft Training Center — Kassala",
          duration_ar: "3 أسابيع (45 ساعة)",
          duration_en: "3 Weeks (45 Hours)",
          state_ar: "كسلا",
          state_en: "Kassala",
          skill_ar: "اللحام القوسي وتشكيل الهياكل المعدنية",
          skill_en: "Arc/TIG Welding & Metal Fabrication",
          target_level: 4
        },
        {
          id: "crs-vc-3",
          specialization: "vocational_crafts",
          title_ar: "التشخيص الإلكتروني وصيانة المركبات الحديثة (OBD-II)",
          title_en: "Automotive Electronics & OBD-II Diagnostics",
          provider_ar: "مركز التدريب المهني السوداني الكوري (KOICA VTC)",
          provider_en: "KOICA Vocational Training Center — Khartoum",
          duration_ar: "أسبوعان (36 ساعة)",
          duration_en: "2 Weeks (36 Hours)",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          skill_ar: "تشخيص أعطال المركبات والميكانيكا الخفيفة",
          skill_en: "Automotive Diagnostics & Light Vehicle Repair",
          target_level: 4
        }
      ],
      jobs: [
        {
          id: "vac-vc-1",
          specialization: "vocational_crafts",
          title_ar: "فني سباكة وتمديدات وشبكات مياه",
          title_en: "Plumbing, PPR Piping & Water Networks Technician",
          org_ar: "شركة الأمل للإنشاءات ومشاريع المياه",
          org_en: "Al-Amal Construction & Water Projects Co.",
          sector_ar: "الصناعة والحرف",
          sector_en: "Industry & Skilled Crafts",
          state_ar: "الجزيرة",
          state_en: "Gezira",
          required_skills: [
            { code: "VC-PLM", name_ar: "السباكة والتمديدات الحرارية واختبار الشبكات (PPR)", name_en: "Plumbing, PPR Piping & Hydrostatic Testing", req_level: 4, weight: 0.50, is_mandatory: true, is_informal: true },
            { code: "VC-WLD", name_ar: "اللحام القوسي وتشكيل الهياكل المعدنية", name_en: "Arc/TIG Welding & Metal Fabrication", req_level: 3, weight: 0.30, is_mandatory: false, is_informal: true },
            { code: "VC-WIR", name_ar: "التمديدات الكهربائية المنزلية ولوحات القواطع", name_en: "Building Electrical Wiring & Breaker Boards", req_level: 2, weight: 0.20, is_mandatory: false, is_informal: true }
          ]
        },
        {
          id: "vac-vc-2",
          specialization: "vocational_crafts",
          title_ar: "فني لحام وتشكيل هياكل معدنية ميداني",
          title_en: "Structural Welding & Metalwork Craftsman",
          org_ar: "ورش الصناعات المعدنية — كسلا",
          org_en: "Metal Industries Workshops — Kassala",
          sector_ar: "الصناعة والحرف",
          sector_en: "Industry & Skilled Crafts",
          state_ar: "كسلا",
          state_en: "Kassala",
          required_skills: [
            { code: "VC-WLD", name_ar: "اللحام القوسي وتشكيل الهياكل المعدنية", name_en: "Arc/TIG Welding & Metal Fabrication", req_level: 4, weight: 0.60, is_mandatory: true, is_informal: true },
            { code: "VC-CRP", name_ar: "النجارة المعمارية وتفصيل الألمنيوم", name_en: "Architectural Carpentry & Aluminum Fabrication", req_level: 3, weight: 0.20, is_mandatory: false, is_informal: true },
            { code: "VC-PLM", name_ar: "السباكة والتمديدات الحرارية واختبار الشبكات (PPR)", name_en: "Plumbing, PPR Piping & Hydrostatic Testing", req_level: 2, weight: 0.20, is_mandatory: false, is_informal: true }
          ]
        },
        {
          id: "vac-vc-3",
          specialization: "vocational_crafts",
          title_ar: "فني صيانة مركبات وتشخيص إلكتروني",
          title_en: "Automotive Diagnostics & Repair Technician",
          org_ar: "مركز خدمات النقل والأسطول الوطني — الخرطوم بحري",
          org_en: "National Fleet & Transport Service Center — Bahri",
          sector_ar: "الصناعة والحرف",
          sector_en: "Industry & Skilled Crafts",
          state_ar: "الخرطوم",
          state_en: "Khartoum",
          required_skills: [
            { code: "VC-AUT", name_ar: "تشخيص أعطال المركبات والميكانيكا الخفيفة", name_en: "Automotive Diagnostics & Light Vehicle Repair", req_level: 4, weight: 0.55, is_mandatory: true, is_informal: true },
            { code: "VC-WIR", name_ar: "التمديدات الكهربائية المنزلية ولوحات القواطع", name_en: "Building Electrical Wiring & Breaker Boards", req_level: 3, weight: 0.25, is_mandatory: false, is_informal: true },
            { code: "VC-WLD", name_ar: "اللحام القوسي وتشكيل الهياكل المعدنية", name_en: "Arc/TIG Welding & Metal Fabrication", req_level: 2, weight: 0.20, is_mandatory: false, is_informal: true }
          ]
        }
      ]
    }
  };

  // ---------------------------------------------------------------------------
  // 4. Complete Bilingual Translation Dictionary (AR <-> EN)
  // ---------------------------------------------------------------------------
  var I18N = {
    ar: {
      brand: {
        shortName: "NSIS",
        name: "منصة ذكاء المهارات الوطنية (NSIS)",
        sub: "جمهورية السودان • نظام ذكاء المهارات الوطني",
        tagline: "بيانات ذكية.. قرارات أدق.. ومستقبل مهني واعد لأبناء الوطن",
        flagTitle: "جمهورية السودان — منصة ذكاء المهارات الوطنية (NSIS)"
      },
      nav: {
        menu: "☰ القائمة",
        home: "الرئيسية",
        backToHome: "العودة للرئيسية",
        prevPage: "الصفحة السابقة",
        nextPage: "الصفحة التالية",
        quickStart: "✨ البدء السريع",
        aboutGuide: "📘 نبذة ودليل الاستخدام",
        signIn: "تسجيل الدخول",
        signOut: "تسجيل الخروج",
        signOutSwitch: "🔒 تسجيل الخروج وتبديل الحساب",
        pagesLabel: "الصفحات المتاحة",
        filterPages: "🔍 فلتر الصفحات...",
        langToggle: "EN",
        online: "متصل",
        offline: "دون اتصال",
        syncTooltip: "اضغط لمحاكاة انقطاع أو عودة الإنترنت ومزامنة طابور العمليات المحلي"
      },
      search: {
        placeholder: "🔍 ابحث عن وظائف، مهارات، دورات، جامعات وتخصصات...",
        ariaLabel: "بحث حي شامل في المنصة",
        clear: "مسح البحث",
        noResults: "لا توجد نتائج مطابقة لبحثك. جرّب كلمة أخرى مثل: حاسوب، كهرباء، الخرطوم، أو تقييم.",
        categories: {
          pages: "صفحات المنصة",
          specializations: "التخصصات الوطنية",
          skills: "المهارات",
          jobs: "الفرص والوظائف",
          courses: "الدورات والبرامج التدريبية",
          universities: "الجامعات والمعاهد السودانية"
        }
      },
      roles: {
        auth: "بوابة الدخول والتسجيل",
        jobseeker: "بوابة الباحث عن عمل",
        employer: "بوابة صاحب العمل",
        trainer: "بوابة مركز التدريب",
        analyst: "بوابة المحلل الحكومي",
        attestor: "بوابة المرشد المعتمد",
        admin: "بوابة إدارة النظام والأمان"
      },
      landing: {
        loginBtn: "🔐 تسجيل الدخول",
        registerBtn: "+ إنشاء حساب جديد",
        ussdLink: "خدمة الهواتف (USSD / SMS)",
        verifyQrLink: "التحقق من الشهادات (QR)",
        guideLink: "📘 نبذة عن المنصة ودليل الاستخدام",
        slides: [
          {
            tag: "منصة ذكاء المهارات الوطنية • NSIS",
            title: "تقييم عملي ذكي.. وفرص مبنية على كفاءتك",
            desc: "اربط مهاراتك العملية وتخصصك الأكاديمي أو الحرفي بمسارات التدريب وسوق العمل في جمهورية السودان بوضوح وسهولة."
          },
          {
            tag: "للأفراد والخريجين والحرفيين",
            title: "اعرف جاهزيتك الحقيقية وسد فجواتك بثقة",
            desc: "اختبارات عملية متخصصة لكل مجال تقودك إلى مسار تعلّم واضح وشهادات رقمية موثّقة."
          },
          {
            tag: "للشركات ومراكز التدريب",
            title: "مطابقة عادلة تعتمد على المهارات",
            desc: "اكتشف المرشحين وفق مستويات إتقانهم الفعلية مع حماية كاملة لخصوصية البيانات."
          },
          {
            tag: "للجامعات وصناع القرار",
            title: "مواءمة التعليم والتدريب مع احتياجات السوق",
            desc: "مؤشرات مجمّعة تساعد على تطوير المناهج وتوجيه التدريب المهني بفاعلية."
          }
        ]
      },
      auth: {
        loginTitle: "تسجيل الدخول",
        loginSub: "أدخل اسم المستخدم أو الرقم الوطني للمتابعة",
        usernameLabel: "اسم المستخدم أو الرقم الوطني السوداني",
        usernamePlaceholder: "أدخل اسم المستخدم أو الرقم الوطني الخاص بك",
        passwordLabel: "الرقم السري",
        passwordPlaceholder: "أدخل الرقم السري الخاص بالحساب...",
        passwordHint: "💡 إرشاد: يتكون الرقم السري من 8 خانات على الأقل باللغة الإنجليزية (لا يقبل الحروف العربية)، ويضم حرفاً كبيراً (A-Z) وحرفاً صغيراً (a-z) وأرقاماً (0-9) ورمزاً خاصاً (@#$%).",
        forgotLink: "🔑 نسيت كلمة المرور؟ استعادة الحساب",
        newUserBtn: "+ مستخدم جديد",
        registerTitle: "إنشاء حساب وطني جديد",
        universityLabel: "الجامعة / الكلية التقنية / معهد التدريب السوداني",
        specializationLabel: "التخصص الأكاديمي أو المهني الدقيق",
        stateLabel: "الولاية السودانية",
        educationLabel: "الحالة الدراسية / المؤهل التعليمي",
        completeRegBtn: "✓ إتمام إنشاء الحساب الآن",
        backToLogin: "العودة لتسجيل الدخول",
        nextStep: "التالي ←",
        prevStep: "→ السابق"
      },
      profile: {
        title: "الملف المهني ومصفوفة المهارات",
        universityLabel: "الجامعة / المعهد",
        specializationLabel: "التخصص النشط",
        switchSpecNotice: "تغيير التخصص يُحدّث المهارات، الاختبارات العملية، التزكية الآلية، الدورات، والوظائف المقترحة فوراً.",
        saveProfileBtn: "حفظ البيانات وتفعيل محرك المطابقة الذكي",
        addSkillTitle: "إضافة مهارة جديدة إلى ملفك",
        deleteSkillBtn: "حذف المهارة",
        verifyAutoBtn: "تزكية آلية باختبار عملي",
        requestAttestBtn: "طلب تزكية مرشد"
      },
      assessments: {
        centerTitle: "مركز التقييم العملي الموثّق",
        centerSub: "تظهر اختبارات وتقييمات تخصصك المحدد فقط ببيئة هادئة ومعايير موضوعية.",
        startExamBtn: "▶ ابدأ الاختبار الآن",
        submitExamBtn: "✓ تسليم الإجابة واعتماد التقييم",
        backToListBtn: "العودة لقائمة الاختبارات",
        timerReady: "المؤقت جاهز (لا يبدأ قبل اختيار البدء)",
        pauseTimer: "⏸ إيقاف مؤقت",
        resumeTimer: "▶ استئناف الوقت",
        hideTimer: "🙈 إخفاء المؤقت",
        showTimer: "👁 إظهار المؤقت",
        selectPrompt: "يرجى اختيار إحدى الإجابات أولاً قبل تسليم الاختبار.",
        nextQuestion: "السؤال التالي",
        prevQuestion: "السؤال السابق",
        questionOf: "السؤال {current} من {total}",
        noPreselectedNotice: "لم يتم تحديد أي إجابة مسبقاً — اختر الإجابة الصحيحة بنفسك.",
        attestationCenterTitle: "مركز التزكية الآلية للمهارات التخصصية",
        attestationStartBtn: "بدء اختبار التزكية الآلية"
      },
      gap: {
        title: "تقرير الفجوة المهارية الكمي",
        targetVacancy: "الوظيفة المستهدفة",
        requiredLvl: "المطلوب",
        currentLvl: "الفعلي",
        weight: "الوزن",
        gapPct: "الفجوة",
        confidence: "درجة الثقة المعايرة",
        recommendedCourses: "التوصيات التدريبية لسد الفجوة"
      },
      jobs: {
        title: "الوظائف والفرص المطابقة لتخصصك",
        blindBadge: "مطابقة عادلة محمية الهوية",
        expressInterest: "إبداء الاهتمام بالوظيفة",
        appealBtn: "طلب مراجعة بشرية",
        deleteVacancy: "حذف الشاغر"
      },
      confirmDelete: {
        title: "تأكيد الحذف",
        defaultMessage: "هل أنت متأكد من رغبتك في حذف هذا العنصر؟ لا يمكن التراجع عن هذا الإجراء بعد التنفيذ.",
        itemPrefix: "العنصر المحدد:",
        confirmBtn: "نعم، تأكيد الحذف",
        cancelBtn: "إلغاء"
      },
      guideModal: {
        title: "نبذة عن المنصة، دليل الاستخدام، والمساعدة",
        subtitle: "منصة ذكاء المهارات الوطنية (NSIS) — جمهورية السودان",
        close: "إغلاق",
        tabs: {
          about: "نبذة عن المنصة",
          guide: "دليل الاستخدام المبسط",
          faq: "المساعدة والأسئلة الشائعة"
        }
      },
      footer: {
        copyright: "© 2026 منصة ذكاء المهارات الوطنية (NSIS) — جميع الحقوق الفكرية محفوظة.",
        subline: "بنية معيارية مفتوحة للمهارات والتوظيف العادل في جمهورية السودان • دعم العربية والإنجليزية والعمل دون اتصال.",
        aboutBtn: "نبذة عن المنصة",
        guideBtn: "دليل الاستخدام",
        helpBtn: "المساعدة والأسئلة"
      },
      statuses: {
        verified: "موثّقة ✓",
        pending: "قيد المراجعة",
        approved: "معتمدة ✓",
        selfDeclared: "إقرار ذاتي",
        assessed: "مقيّمة ومزكّاة آلياً ✓",
        certified: "شهادة مركز ✓",
        attested: "مزكّاة مجتمعياً ✓"
      },
      errors: {
        requiredFields: "يرجى إكمال كافة الحقول المطلوبة.",
        unauthorized: "يرجى تسجيل الدخول للمتابعة.",
        offlineQueued: "أنت في وضع عدم الاتصال — تم حفظ العملية محلياً وستُزامن تلقائياً عند عودة الشبكة."
      }
    },
    en: {
      brand: {
        shortName: "NSIS",
        name: "National Skill Intelligence System (NSIS)",
        sub: "Republic of the Sudan • National Skill Intelligence System",
        tagline: "Smart Data.. Sharper Decisions.. A Promising Career Future for Sudan",
        flagTitle: "Republic of the Sudan — National Skill Intelligence System (NSIS)"
      },
      nav: {
        menu: "☰ Menu",
        home: "Home",
        backToHome: "Back to Home",
        prevPage: "Previous Page",
        nextPage: "Next Page",
        quickStart: "✨ Quick Start",
        aboutGuide: "📘 About & User Guide",
        signIn: "Sign In",
        signOut: "Sign Out",
        signOutSwitch: "🔒 Sign Out & Switch Account",
        pagesLabel: "Available Pages",
        filterPages: "🔍 Filter pages...",
        langToggle: "عربي",
        online: "Online",
        offline: "Offline",
        syncTooltip: "Click to simulate offline/online toggle and sync local operation queue"
      },
      search: {
        placeholder: "🔍 Search jobs, skills, courses, Sudanese universities & specializations...",
        ariaLabel: "Live platform-wide search",
        clear: "Clear search",
        noResults: "No matching results found. Try keywords like: Computer Science, Python, Electrical, Khartoum, or Assessment.",
        categories: {
          pages: "Platform Pages",
          specializations: "National Specializations",
          skills: "Skills Catalog",
          jobs: "Matched Vacancies",
          courses: "Training Courses",
          universities: "Sudanese Universities & Institutes"
        }
      },
      roles: {
        auth: "Sign In & Registration Portal",
        jobseeker: "Job Seeker Portal",
        employer: "Employer Portal",
        trainer: "Training Center Portal",
        analyst: "Government Policy Analyst Portal",
        attestor: "Certified Community Attestor Portal",
        admin: "System Administration & Security Portal"
      },
      landing: {
        loginBtn: "🔐 Sign In",
        registerBtn: "+ Create New Account",
        ussdLink: "Feature Phone Service (USSD / SMS)",
        verifyQrLink: "Verify QR Certificates",
        guideLink: "📘 About Platform & User Guide",
        slides: [
          {
            tag: "National Skill Intelligence System • NSIS",
            title: "Smart Practical Assessment.. Opportunities Built on Your Competency",
            desc: "Connect your academic specialization or field craft skills directly to targeted training and fair employment across Sudan."
          },
          {
            tag: "For Graduates, Students & Craftsmen",
            title: "Measure Your True Readiness & Bridge Skill Gaps Confidently",
            desc: "Domain-tailored practical exams guide you to clear learning pathways and nationally verifiable digital skill cards."
          },
          {
            tag: "For Employers & Training Centers",
            title: "Fair Skill-First Blind Screening & Matching",
            desc: "Discover verified candidates based on objective proficiency levels while safeguarding personal privacy."
          },
          {
            tag: "For Universities & Policymakers",
            title: "Align Higher Education & Vocational Training with Market Needs",
            desc: "Aggregated workforce indicators help modernize curricula and target vocational programs effectively."
          }
        ]
      },
      auth: {
        loginTitle: "Sign In",
        loginSub: "Enter your username or Sudanese National ID to continue",
        usernameLabel: "Username or Sudanese National ID",
        usernamePlaceholder: "Enter your username or National ID",
        passwordLabel: "Password",
        passwordPlaceholder: "Enter account password...",
        passwordHint: "💡 Hint: Password must be at least 8 English characters (no Arabic letters), containing uppercase (A-Z), lowercase (a-z), digit (0-9), and special symbol (@#$%).",
        forgotLink: "🔑 Forgot Password? Recover Account",
        newUserBtn: "+ New User",
        registerTitle: "Create New National Account",
        universityLabel: "Sudanese University / Technical College / Vocational Institute",
        specializationLabel: "Academic or Vocational Specialization",
        stateLabel: "Sudanese State",
        educationLabel: "Academic Status / Educational Qualification",
        completeRegBtn: "✓ Complete Registration Now",
        backToLogin: "Back to Sign In",
        nextStep: "Next →",
        prevStep: "← Previous"
      },
      profile: {
        title: "Professional Profile & Skills Matrix",
        universityLabel: "University / Institute",
        specializationLabel: "Active Specialization",
        switchSpecNotice: "Changing your specialization immediately updates your skills catalog, practical assessments, automated attestation tests, courses, and recommended jobs.",
        saveProfileBtn: "Save Profile & Activate Smart Matching Engine",
        addSkillTitle: "Add a New Skill to Your Profile",
        deleteSkillBtn: "Delete Skill",
        verifyAutoBtn: "Auto-Verify via Practical Test",
        requestAttestBtn: "Request Mentor Attestation"
      },
      assessments: {
        centerTitle: "Verified Practical Assessment Center",
        centerSub: "Displays strictly assessments tailored to your selected specialization in a calm, distraction-free environment.",
        startExamBtn: "▶ Start Assessment Now",
        submitExamBtn: "✓ Submit Answer & Verify Competency",
        backToListBtn: "Back to Assessments List",
        timerReady: "Timer Ready (Does not start until you click Start)",
        pauseTimer: "⏸ Pause Timer",
        resumeTimer: "▶ Resume Timer",
        hideTimer: "🙈 Hide Timer",
        showTimer: "👁 Show Timer",
        selectPrompt: "Please select an answer first before submitting the assessment.",
        nextQuestion: "Next Question",
        prevQuestion: "Previous Question",
        questionOf: "Question {current} of {total}",
        noPreselectedNotice: "No answer is pre-selected — choose your answer carefully.",
        attestationCenterTitle: "Automated Domain Skill Attestation Center",
        attestationStartBtn: "Start Automated Attestation"
      },
      gap: {
        title: "Quantitative Skill Gap Report",
        targetVacancy: "Target Job Vacancy",
        requiredLvl: "Required",
        currentLvl: "Current",
        weight: "Weight",
        gapPct: "Gap",
        confidence: "Calibrated Match Confidence",
        recommendedCourses: "Recommended Training Courses to Bridge Gaps"
      },
      jobs: {
        title: "Matched Jobs & Opportunities for Your Specialization",
        blindBadge: "Blind-Screened Fair Matching",
        expressInterest: "Express Interest in Vacancy",
        appealBtn: "Request Human Review",
        deleteVacancy: "Delete Vacancy"
      },
      confirmDelete: {
        title: "Confirm Deletion",
        defaultMessage: "Are you sure you want to delete this item? This action cannot be undone.",
        itemPrefix: "Selected item:",
        confirmBtn: "Yes, Delete",
        cancelBtn: "Cancel"
      },
      guideModal: {
        title: "About NSIS, Simplified User Guide & Help",
        subtitle: "National Skill Intelligence System (NSIS) — Republic of the Sudan",
        close: "Close",
        tabs: {
          about: "About & Overview",
          guide: "User Guide",
          faq: "Help & FAQ"
        }
      },
      footer: {
        copyright: "© 2026 National Skill Intelligence System (NSIS) — All Intellectual Property Rights Reserved.",
        subline: "Standardized Competency Intelligence & Fair Employment Infrastructure for Sudan • Bilingual AR/EN & Offline-First.",
        aboutBtn: "About NSIS",
        guideBtn: "User Guide",
        helpBtn: "Help & FAQ"
      },
      statuses: {
        verified: "Verified ✓",
        pending: "Pending Review",
        approved: "Approved ✓",
        selfDeclared: "Self-Declared",
        assessed: "Auto-Assessed & Verified ✓",
        certified: "Center Certified ✓",
        attested: "Community Attested ✓"
      },
      errors: {
        requiredFields: "Please complete all required fields.",
        unauthorized: "Please sign in to continue.",
        offlineQueued: "You are currently offline — operation saved locally and will auto-sync when connectivity returns."
      }
    }
  };

  // Additional AR -> EN exact/fragment pairs to cover every UI element when switching to EN
  I18N.extra_ar_to_en = [
    ["نبذة ودليل الاستخدام", "About & User Guide"],
    ["نبذة عن المنصة ودليل الاستخدام", "About Platform & User Guide"],
    ["العودة للرئيسية", "Back to Home"],
    ["الصفحة السابقة", "Previous Page"],
    ["الصفحة التالية", "Next Page"],
    ["تأكيد الحذف", "Confirm Deletion"],
    ["نعم، تأكيد الحذف", "Yes, Delete"],
    ["هل أنت متأكد من رغبتك في حذف هذا العنصر؟", "Are you sure you want to delete this item?"],
    ["لا يمكن التراجع عن هذا الإجراء بعد التنفيذ.", "This action cannot be undone."],
    ["جميع الحقوق الفكرية محفوظة", "All Intellectual Property Rights Reserved"],
    ["المساعدة والأسئلة الشائعة", "Help & FAQ"],
    ["دليل الاستخدام المبسط", "Simplified User Guide"],
    ["نبذة عن المنصة", "About NSIS"],
    ["ابحث عن وظائف، مهارات، دورات، جامعات وتخصصات...", "Search jobs, skills, courses, universities & specializations..."],
    ["التخصص الأكاديمي أو المهني", "Academic or Vocational Specialization"],
    ["الجامعة / الكلية التقنية / المعهد", "University / Technical College / Institute"],
    ["جامعة بحري", "University of Bahri"],
    ["جامعة كرري", "Karary University"],
    ["جامعة كردفان — الأبيض", "University of Kordofan (El-Obeid)"],
    ["جامعة بخت الرضا — الدويم", "University of Bakht Al-Ruda (Ed Dueim)"],
    ["جامعة شندي", "Shendi University"],
    ["جامعة دنقلا", "University of Dongola"],
    ["جامعة وادي النيل — عطبرة", "Nile Valley University (Atbara)"],
    ["الكليات التقنية ومعاهد التدريب المهني (KOICA / NCTVTA)", "Technical Colleges & Vocational Training Institutes (KOICA / NCTVTA)"],
    ["أخرى / تعلم ذاتي وخبرة ميدانية", "Other / Self-Taught & Field Experience"],
    ["علوم الحاسوب وتقنية المعلومات", "Computer Science & IT"],
    ["الهندسة الكهربائية والإلكترونية", "Electrical & Electronic Engineering"],
    ["الهندسة الميكانيكية والصيانة", "Mechanical Engineering & Maintenance"],
    ["الهندسة المدنية والمعمارية", "Civil & Architectural Engineering"],
    ["المحاسبة والمالية والمصارف", "Accounting & Finance"],
    ["إدارة الأعمال والموارد البشرية", "Business Administration & HR"],
    ["التمريض والعلوم الصحية", "Nursing & Health Sciences"],
    ["الهندسة الزراعية وتقنية الغذاء", "Agricultural Engineering & Food Tech"],
    ["الطاقة الشمسية والمتجددة", "Solar & Renewable Energy"],
    ["الحرف المهنية والتقنية التطبيقية", "Vocational Skilled Crafts"],
    ["السؤال التالي", "Next Question"],
    ["السؤال السابق", "Previous Question"],
    ["مركز التزكية الآلية للمهارات التخصصية", "Automated Domain Skill Attestation Center"],
    ["بدء اختبار التزكية الآلية", "Start Automated Attestation"],
    ["حذف المهارة", "Delete Skill"],
    ["حذف 🗑️", "Delete 🗑️"],
    ["إغلاق", "Close"],
    ["إلغاء", "Cancel"],
    ["الصفحات المتاحة", "Available Pages"],
    ["فلتر الصفحات...", "Filter pages..."],
    ["دون اتصال", "Offline"],
    ["متصل", "Online"],
    ["تسجيل الدخول", "Sign In"],
    ["إنشاء حساب جديد", "Create New Account"],
    ["تقييم عملي ذكي.. وفرص مبنية على كفاءتك", "Smart Practical Assessment.. Opportunities Built on Your Competency"],
    ["اربط مهاراتك العملية بمسارات التدريب وسوق العمل في جمهورية السودان بوضوح وسهولة.", "Connect your practical skills to training pathways and the job market in Sudan clearly and seamlessly."],
    ["اعرف جاهزيتك الحقيقية وسد فجواتك بثقة", "Know Your True Readiness & Bridge Gaps Confidently"],
    ["اختبارات عملية هادئة تقودك إلى مسار تعلّم واضح وشهادات رقمية موثّقة.", "Calm practical assessments leading to a clear learning path and verified digital certificates."],
    ["مطابقة عادلة تعتمد على المهارات", "Fair Skill-Based Matching"],
    ["اكتشف المرشحين وفق مستويات إتقانهم الفعلية مع حماية كاملة لخصوصية البيانات.", "Discover candidates by verified proficiency levels with complete data privacy protection."],
    ["مواءمة التعليم والتدريب مع احتياجات السوق", "Aligning Education & Training with Market Needs"],
    ["مؤشرات مجمّعة تساعد على تطوير المناهج وتوجيه التدريب المهني بفاعلية.", "Aggregated indicators supporting curriculum modernization and targeted vocational training."],
    ["البدء السريع", "Quick Start"],
    ["دليل سريع", "Quick Guide"],
    ["بوابة الدخول والخدمات العامة", "Sign-In & Public Services Portal"],
    ["تسجيل الدخول إلى الحساب", "Sign In to Account"],
    ["إنشاء حساب وطني جديد", "Create New National Account"],
    ["خدمة الهواتف بدون إنترنت (USSD / SMS)", "Offline Feature Phone Service (USSD / SMS)"],
    ["فحص والتحقق من الشهادات", "Verify Digital Certificates"],
    ["صفحات", "Pages"],
    ["لا توجد نتائج مطابقة", "No matching results found"]
  ];

  // ---------------------------------------------------------------------------
  // 5. Bilingual 3-Tab Guide Content (About / User Guide / Help & FAQ)
  // ---------------------------------------------------------------------------
  var GUIDE = {
    ar: {
      about: {
        heading: "كيف تسد منصة ذكاء المهارات الوطنية (NSIS) فجوة المهارات في السودان؟",
        summary: "منصة ذكاء المهارات الوطنية (NSIS) هي بنية رقمية وطنية تجمع بين التقييم العملي الموضوعي للمهارات، والربط بالجامعات والمعاهد السودانية، والمطابقة الوظيفية العادلة المحمية الهوية، لتمكين الشباب والحرفيين من إثبات كفاءاتهم الفعلية والوصول إلى فرص عمل وتدريب حقيقية في كافة ولايات السودان.",
        pillars: [
          {
            icon: "🎯",
            title: "تقييم متخصص لكل مجال (10 تخصصات وطنية)",
            body: "عند اختيار جامعتك وتخصصك (مثل علوم الحاسوب، الهندسة الكهربائية، التمريض، أو الحرف المهنية)، تتكيّف المنصة تلقائياً لتعرض لك مهارات واختبارات عملية ودورات ووظائف تخصصك فقط دون أي تداخل."
          },
          {
            icon: "🛡️",
            title: "مطابقة عادلة محمية الهوية (Blind Screening)",
            body: "تقارن خوارزميات المطابقة مهاراتك الموثّقة بمتطلبات الشواغر دون كشف اسمك أو رقمك الوطني أو نوعك الاجتماعي أثناء الفرز الأولي، ولا تُكشف وسيلة التواصل إلا بموافقتك الصريحة."
          },
          {
            icon: "🪪",
            title: "توثيق متعدد القنوات وبطاقة مهارة برمز QR",
            body: "يمكن توثيق المهارات عبر الاختبار العملي الآلي، أو شهادة مركز تدريب معتمد، أو تزكية مرشد مجتمعي للحرفيين الميدانيين، مع إصدار بطاقة مهارة رقمية قابلة للتحقق الفوري برمز QR."
          },
          {
            icon: "📶",
            title: "جاهزية العمل دون اتصال والهواتف الأساسية (USSD/SMS)",
            body: "تعمل المنصة في وضع عدم الاتصال بحفظ المحاولات محلياً ومزامنتها تلقائياً عند عودة الشبكة، كما تتيح للمواطنين الوصول عبر خدمة USSD (*XXX#) والرسائل القصيرة SMS."
          }
        ],
        legalNote: "تنويه: بطاقة المهارة الرقمية تُثبت الكفاءة العملية والتطبيقية وفق معايير التقييم الموضوعي، وتُكمل المؤهلات الأكاديمية الجامعية دون أن تحل محلها قانونياً."
      },
      guide: {
        heading: "دليل الاستخدام المبسط حسب دورك في المنصة",
        roles: [
          {
            icon: "🎓",
            title: "1. الباحث عن عمل / الطالب / الحرفي",
            steps: [
              "سجّل حسابك وحدد ولايتك، جامعتك أو معهدك، وتخصصك الأكاديمي أو المهني الدقيق.",
              "افتح «الملف المهني ومصفوفة المهارات» لإضافة مهاراتك الحالية وتحديث تخصصك في أي وقت.",
              "انتقل إلى «مركز الاختبارات والتزكية الآلية» واختر المهارة؛ لن يبدأ المؤقت إلا بعد الضغط على «ابدأ الاختبار الآن».",
              "استعرض «تقرير الفجوة المهارية» للتعرّف على الدورات الموصى بها، ثم تصفح «الوظائف المطابقة» وبطاقة المهارة QR."
            ]
          },
          {
            icon: "🏢",
            title: "2. صاحب العمل / المؤسسة",
            steps: [
              "انشر شواغرك الوظيفية مع تحديد المهارات المطلوبة وأوزانها النسبية (مجموع الأوزان = 100%).",
              "تصفح قائمة «المرشحين المطابقين» عبر الرموز المجهّلة (مثل #A-1042) ودرجات المطابقة والثقة المعايرة.",
              "اطلب التواصل مع المرشح المناسب ليصلك رقم هاتفه بعد موافقته، وتحقق من أي شهادة عبر بوابة QR."
            ]
          },
          {
            icon: "📚",
            title: "3. مركز التدريب المعتمد",
            steps: [
              "أضف برامجك التدريبية المصممة لسد الفجوات المهارية في تخصصات سوق العمل.",
              "وثّق اجتياز المتدربين وأصدر شهادات مهارة رقمية بكود تحقق فريد (QR) قابل للفحص الفوري."
            ]
          },
          {
            icon: "🤝",
            title: "4. المرشد المجتمعي المعتمد",
            steps: [
              "راجع طلبات التزكية الميدانية المقدمة من الحرفيين وأصحاب الخبرة العملية غير الرسمية.",
              "تحقق من الأدلة الميدانية واعتمد التزكية لترقية مستوى مهارة المتقدم في المنصة."
            ]
          },
          {
            icon: "📊",
            title: "5. المحلل الحكومي ومدير النظام",
            steps: [
              "راقب الفجوات المهارية مجمّعةً حسب الولاية والقطاع مع تطبيق حجب العينات الصغيرة (< 10 أفراد).",
              "راجع مؤشرات العدالة الخوارزمية وسجل التدقيق الأمني، وأدر كتالوج المهارات والجامعات المعتمدة."
            ]
          }
        ]
      },
      faq: {
        heading: "المساعدة والأسئلة الشائعة",
        items: [
          {
            q: "كيف أضمن أن تظهر لي اختبارات ومهارات تخصصي فقط؟",
            a: "اختر تخصصك الدقيق عند التسجيل أو من تبويب «المؤهل والمسار» داخل ملفك الشخصي. فور اختيارك لعلوم الحاسوب مثلاً، تعرض المنصة مهارات واختبارات علوم الحاسوب فقط وتُخفي التخصصات الأخرى."
          },
          {
            q: "هل يبدأ عداد الوقت فور فتح صفحة الاختبار؟",
            a: "لا. يظهر لك ملخص المتطلبات أولاً ويبقى المؤقت متوقفاً تماماً، ولا يبدأ العد التنازلي ولا تظهر أي إجابة محددة مسبقاً إلا بعد ضغطك على زر «ابدأ الاختبار الآن»."
          },
          {
            q: "ماذا يحدث إذا انقطع الإنترنت أثناء حل التقييم؟",
            a: "تُحفظ إجاباتك محلياً في المتصفح (IndexedDB) وتُضاف لطابور المزامنة، وبمجرد عودة الاتصال تُزامن تلقائياً مع الخادم لإعادة التصحيح الرسمي وإصدار التوثيق."
          },
          {
            q: "هل ترى الشركات اسمي أو رقمي الوطني أثناء الفرز الأولي؟",
            a: "لا. تظهر الشركات رمزاً مجهّلاً مثل #A-1042 مع مستويات المهارات الموثّقة فقط. ولا يظهر اسمك أو رقم هاتفك إلا بعد موافقتك الصريحة على طلب التواصل."
          },
          {
            q: "كيف أتحقق من صحة شهادة رقمية برمز QR؟",
            a: "يمكن لأي جهة فتح صفحة «التحقق من الشهادات (QR)» من القائمة أو الصفحة الرئيسية وإدخال رمز الشهادة المكون من 12 محرفاً للتحقق الفوري من صحتها وسريانها."
          },
          {
            q: "كيف أستخدم البحث الحي والتنقل السريع؟",
            a: "اكتب أي كلمة بالعربية أو الإنجليزية في مربع البحث العلوي للوصول الفوري إلى الوظائف، المهارات، الدورات، الجامعات، أو الصفحات، واستخدم شريط التنقل أسفل الترويسة للرجوع للرئيسية أو التنقل بين الصفحات."
          }
        ],
        supportTitle: "الدعم الفني والتواصل",
        supportText: "للمساعدة التقنية أو الإبلاغ عن ملاحظات الاعتماد، تواصل مع مكتب دعم منصة ذكاء المهارات الوطنية (NSIS) عبر البريد: support@nsis.gov.sd أو عبر بوابة الهواتف الأساسية *XXX#."
      }
    },
    en: {
      about: {
        heading: "How NSIS Bridges Sudan's Skill Gap & Connects Talent to Fair Opportunities",
        summary: "The National Skill Intelligence System (NSIS) is a unified digital infrastructure combining objective practical skill assessments, Sudanese university & institute integration, and privacy-preserving blind job matching—empowering graduates and field craftsmen across all 18 states to verify real capabilities and access fair opportunities.",
        pillars: [
          {
            icon: "🎯",
            title: "Strict Domain Tailoring (10 National Specializations)",
            body: "Once you select your university and specialization (such as Computer Science, Electrical Engineering, Nursing, or Vocational Crafts), the entire platform adapts to serve skills, practical exams, attestation tests, courses, and vacancies strictly for your field."
          },
          {
            icon: "🛡️",
            title: "Fair Blind Screening & Sovereign Privacy",
            body: "Matching algorithms compare your verified proficiency against vacancy requirements without exposing your name, National ID, gender, or displacement status during initial screening. Contact details are revealed only with your explicit consent."
          },
          {
            icon: "🪪",
            title: "Multi-Path Verification & QR Skill Cards",
            body: "Skills can be verified through automated practical exams, accredited training center certificates, or certified community attestors for informal craftsmen—generating an instant QR-verifiable digital skill card."
          },
          {
            icon: "📶",
            title: "Offline-First PWA & Feature Phone Gateway (USSD/SMS)",
            body: "Assessments and profile updates work offline via local IndexedDB queuing and auto-sync upon reconnection, alongside a *XXX# USSD and SMS gateway for basic phones."
          }
        ],
        legalNote: "Disclaimer: The NSIS Digital Skill Card certifies practical and applied competency under objective rubric standards and complements, without legally replacing, formal university academic degrees."
      },
      guide: {
        heading: "Simplified Step-by-Step User Guide by Role",
        roles: [
          {
            icon: "🎓",
            title: "1. Job Seeker / Student / Craftsman",
            steps: [
              "Register your account and choose your state, Sudanese university/institute, and exact specialization.",
              "Open 'Profile & Skills Matrix' to add current skills or switch your specialization anytime.",
              "Go to 'Practical Assessment Center' and open an exam; the countdown never starts until you click 'Start Assessment Now'.",
              "Review your 'Skill Gap Report' for recommended courses, browse 'Matched Jobs', and share your QR Skill Card."
            ]
          },
          {
            icon: "🏢",
            title: "2. Employer / Hiring Organization",
            steps: [
              "Publish job vacancies specifying required skills and relative weights (summing to 100%).",
              "Review 'Blind-Screened Matched Candidates' identified by masked codes (e.g., #A-1042) and calibrated confidence scores.",
              "Request identity reveal to contact consenting candidates and verify credentials via the Public QR Portal."
            ]
          },
          {
            icon: "📚",
            title: "3. Accredited Training Center",
            steps: [
              "Publish targeted training programs aligned with market skill gaps across specializations.",
              "Record trainee completions and issue tamper-evident digital QR certificates."
            ]
          },
          {
            icon: "🤝",
            title: "4. Certified Community Attestor",
            steps: [
              "Review field attestation requests submitted by informal craftsmen and workshop practitioners.",
              "Inspect field evidence and approve attestations to upgrade verified skill levels."
            ]
          },
          {
            icon: "📊",
            title: "5. Government Analyst & System Admin",
            steps: [
              "Analyze aggregated skill gaps by state and sector with automatic cell suppression for groups under 10 individuals.",
              "Audit algorithmic fairness metrics, review security logs, and manage the national skills & universities directory."
            ]
          }
        ]
      },
      faq: {
        heading: "Help & Frequently Asked Questions",
        items: [
          {
            q: "How do I make sure I only see skills and exams for my specialization?",
            a: "Select your specialization during registration or in the 'Academic & Track' tab of your Profile. When you select Computer Science, for example, all practical exams, attestation tests, and starter skills are strictly Computer Science with zero unrelated engineering questions."
          },
          {
            q: "Does the exam countdown timer start automatically when I open an assessment?",
            a: "No. You always see a calm pre-exam briefing first. The timer stays paused and no answer is pre-selected until you explicitly click 'Start Assessment Now'."
          },
          {
            q: "What happens if my internet disconnects during an assessment?",
            a: "Your submission is stored locally in IndexedDB with a unique UUIDv7 operation ID and automatically syncs for official server-side grading as soon as connectivity returns."
          },
          {
            q: "Can employers see my full name or National ID during initial screening?",
            a: "No. Employers only see a masked candidate alias (e.g., #A-1042) and verified skill levels. Your identity is revealed only after you accept a contact request."
          },
          {
            q: "How does Public QR Certificate Verification work?",
            a: "Anyone can open the 'Verify QR Certificates' screen from the landing page or menu and enter a 12-character certificate code to confirm its authenticity and validity."
          },
          {
            q: "How do Live Search and Inner Navigation work?",
            a: "Type any Arabic or English keyword in the header search bar to jump directly to matching pages, jobs, skills, courses, or universities. Use the sub-navigation bar below the header to go Back to Home or step Previous/Next between pages."
          }
        ],
        supportTitle: "Technical Support & Contact",
        supportText: "For technical support or accreditation inquiries, contact the NSIS Support Desk at support@nsis.gov.sd or dial *XXX# from any basic mobile network."
      }
    }
  };

  // ---------------------------------------------------------------------------
  // 6. Helper Functions Exposed on window
  // ---------------------------------------------------------------------------
  function getT(lang) {
    return I18N[lang === "en" ? "en" : "ar"];
  }

  function t(path, lang) {
    var dict = getT(lang);
    var parts = String(path || "").split(".");
    var cur = dict;
    for (var i = 0; i < parts.length; i++) {
      if (cur && Object.prototype.hasOwnProperty.call(cur, parts[i])) {
        cur = cur[parts[i]];
      } else {
        return path;
      }
    }
    return cur;
  }

  function getSpecialization(code) {
    for (var i = 0; i < SPECIALIZATIONS.length; i++) {
      if (SPECIALIZATIONS[i].code === code) return SPECIALIZATIONS[i];
    }
    return SPECIALIZATIONS[0];
  }

  function domainLabel(code, lang) {
    var spec = getSpecialization(code);
    return lang === "en" ? spec.name_en : spec.name_ar;
  }

  function getDomainBank(code) {
    if (code && Object.prototype.hasOwnProperty.call(DOMAIN_BANKS, code)) {
      return DOMAIN_BANKS[code];
    }
    return DOMAIN_BANKS.computer_science;
  }

  function universityLabel(idOrName, lang) {
    var val = String(idOrName || "").trim();
    for (var i = 0; i < UNIVERSITIES.length; i++) {
      var u = UNIVERSITIES[i];
      if (u.id === val || u.name_ar === val || u.name_en === val || val.indexOf(u.name_ar) !== -1) {
        return lang === "en" ? u.name_en : u.name_ar;
      }
    }
    return val;
  }

  function localSearch(query, lang, extra) {
    var q = String(query || "").trim().toLowerCase();
    var isEn = lang === "en";
    var res = {
      pages: [],
      specializations: [],
      skills: [],
      jobs: [],
      courses: [],
      universities: []
    };
    if (!q) return res;

    // 1. Pages (from extra.pages if provided)
    var pages = (extra && Array.isArray(extra.pages)) ? extra.pages : [];
    for (var p = 0; p < pages.length; p++) {
      var pg = pages[p];
      var pText = [pg.code, pg.title, pg.title_ar, pg.title_en, pg.roleLabel].join(" ").toLowerCase();
      if (pText.indexOf(q) !== -1) {
        res.pages.push(pg);
      }
    }

    // 2. Specializations & Skills
    for (var s = 0; s < SPECIALIZATIONS.length; s++) {
      var sp = SPECIALIZATIONS[s];
      var spText = [sp.code, sp.name_ar, sp.name_en, sp.sector_ar, sp.sector_en].join(" ").toLowerCase();
      if (spText.indexOf(q) !== -1) {
        res.specializations.push({
          code: sp.code,
          icon: sp.icon,
          title: isEn ? sp.name_en : sp.name_ar,
          subtitle: isEn ? sp.sector_en : sp.sector_ar
        });
      }
      for (var k = 0; k < sp.skills.length; k++) {
        var sk = sp.skills[k];
        var skText = [sk.code, sk.name_ar, sk.name_en, sk.category_ar, sk.category_en, sp.name_ar, sp.name_en].join(" ").toLowerCase();
        if (skText.indexOf(q) !== -1) {
          res.skills.push({
            code: sk.code,
            specialization: sp.code,
            name_ar: sk.name_ar,
            name_en: sk.name_en,
            title: isEn ? sk.name_en : sk.name_ar,
            subtitle: isEn ? sp.name_en : sp.name_ar
          });
        }
      }
    }

    // 3. Domain Banks (Jobs & Courses across all 10 domains)
    var domainKeys = Object.keys(DOMAIN_BANKS);
    for (var d = 0; d < domainKeys.length; d++) {
      var bank = DOMAIN_BANKS[domainKeys[d]];
      var jobs = bank.jobs || [];
      for (var j = 0; j < jobs.length; j++) {
        var jb = jobs[j];
        var jbText = [jb.title_ar, jb.title_en, jb.org_ar, jb.org_en, jb.state_ar, jb.state_en, jb.sector_ar, jb.sector_en, jb.specialization].join(" ").toLowerCase();
        if (jbText.indexOf(q) !== -1) {
          res.jobs.push({
            id: jb.id,
            specialization: jb.specialization,
            title: isEn ? jb.title_en : jb.title_ar,
            subtitle: (isEn ? jb.org_en : jb.org_ar) + " • " + (isEn ? jb.state_en : jb.state_ar)
          });
        }
      }
      var courses = bank.courses || [];
      for (var c = 0; c < courses.length; c++) {
        var cr = courses[c];
        var crText = [cr.title_ar, cr.title_en, cr.provider_ar, cr.provider_en, cr.skill_ar, cr.skill_en, cr.state_ar, cr.state_en, cr.specialization].join(" ").toLowerCase();
        if (crText.indexOf(q) !== -1) {
          res.courses.push({
            id: cr.id,
            specialization: cr.specialization,
            title: isEn ? cr.title_en : cr.title_ar,
            subtitle: (isEn ? cr.provider_en : cr.provider_ar) + " • " + (isEn ? cr.duration_en : cr.duration_ar)
          });
        }
      }
    }

    // 4. Universities
    for (var u = 0; u < UNIVERSITIES.length; u++) {
      var uni = UNIVERSITIES[u];
      var uText = [uni.id, uni.name_ar, uni.name_en, uni.state, uni.state_en, uni.type_ar, uni.type_en].join(" ").toLowerCase();
      if (uText.indexOf(q) !== -1) {
        res.universities.push({
          id: uni.id,
          title: isEn ? uni.name_en : uni.name_ar,
          subtitle: (isEn ? uni.state_en : uni.state) + " • " + (isEn ? uni.type_en : uni.type_ar)
        });
      }
    }

    // Cap each category to keep dropdown clean
    res.pages = res.pages.slice(0, 5);
    res.specializations = res.specializations.slice(0, 5);
    res.skills = res.skills.slice(0, 6);
    res.jobs = res.jobs.slice(0, 5);
    res.courses = res.courses.slice(0, 5);
    res.universities = res.universities.slice(0, 5);
    return res;
  }

  global.NSIS_CATALOG = {
    universities: UNIVERSITIES,
    specializations: SPECIALIZATIONS
  };
  global.NSIS_DOMAIN_BANKS = DOMAIN_BANKS;
  global.NSIS_I18N = I18N;
  global.NSIS_GUIDE = GUIDE;

  global.nsisGetT = getT;
  global.nsisT = t;
  global.nsisGetSpecialization = getSpecialization;
  global.nsisDomainLabel = domainLabel;
  global.nsisGetDomainBank = getDomainBank;
  global.nsisUniversityLabel = universityLabel;
  global.nsisLocalSearch = localSearch;
})(typeof window !== "undefined" ? window : globalThis);
