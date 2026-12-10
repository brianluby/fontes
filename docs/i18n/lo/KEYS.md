> ນີ້ແມ່ນການແປໂດຍມີເຄື່ອງຈັກຊ່ວຍ. ສະບັບພາສາອັງກິດແມ່ນສະບັບທີ່ມີຜົນບັງຄັບ.

# ກະແຈ API

ເກືອບທຸກແຫຼ່ງໃນ Fontes ເຮັດວຽກໄດ້ໂດຍບໍ່ມີກະແຈ. ມີສີ່ແຫຼ່ງທີ່ຕ້ອງການກະແຈຟຣີ:

| ກະແຈ | ເປີດໃຫ້ໃຊ້ | ຖ້າບໍ່ມີມັນ |
|---|---|---|
| `WLM_FR_PISTE_CLIENT_ID` + `WLM_FR_PISTE_CLIENT_SECRET` | ຝຣັ່ງ: Judilibre (ຄຳຕັດສິນຂອງສານ) ແລະ Légifrance (ນິຕິກຳ) | ຝຣັ່ງຖືກປິດ. `list_jurisdictions` ສະແດງມັນວ່າບໍ່ເຮັດວຽກ. |
| `WLM_US_GOVINFO_KEY` | ສະຫະລັດ: ການຄົ້ນຫາ govinfo (ຄຳພິພາກສາຂອງສານລັດຖະບານກາງ, Statutes at Large, public laws) | Fontes ໃຊ້ `DEMO_KEY` ທີ່ໃຊ້ຮ່ວມກັນ: ປະມານ 10 ການຄົ້ນຫາຕໍ່ມື້ ຕໍ່ທີ່ຢູ່ IP. ການເປີດຄຳຕັດສິນທີ່ຮູ້ຈັກແລ້ວ ແລະ US Code ບໍ່ຕ້ອງການກະແຈ. |
| `WLM_US_COURTLISTENER_KEY` | ສານລັດຂອງສະຫະລັດ (`us-states`): ຄຳພິພາກສາຂອງສານສູງສຸດ ແລະ ສານອຸທອນຂອງທັງ 50 ລັດ ແລະ DC, ຈາກ CourtListener | ຄຳຕັດສິນຈາກ CourtListener ຖືກປິດ (`list_jurisdictions` ສະແດງວ່າບໍ່ເຮັດວຽກ). ສານຂອງ Illinois, South Dakota, Washington, West Virginia, Virginia, ມອນຕານາ, ເມນ, ໄອໂອວາ, ນິວເມັກຊິໂກ, ໂຣດໄອແລນ, ເຂດໂຄລຳເບຍ, ໂຄໂລລາໂດ, ຄອນເນັກຕິຄັດ, ໂອໄຮໂອ, ວໍຢໍມິງ ແລະ ເດລາແວ ພ້ອມທັງຄຳຕັດສິນເກົ່າຈາກບັນທຶກຂອງ Lexifina ຍັງຕອບຢູ່. |
| `WLM_NZ_LEGISLATION_KEY` | ນິວຊີແລນ: ນິຕິກຳຈາກຫ້ອງການ Parliamentary Counsel Office (legislation.govt.nz), ຜູ້ເຜີຍແຜ່ທາງການ | ນິວຊີແລນຍັງຕອບຈາກບັນທຶກຂອງ Lexifina ເໝືອນເດີມ (ບໍ່ແມ່ນຜູ້ເຜີຍແຜ່ທາງການ ແລະ ອາດຊ້າກວ່າ) |
| `WLM_NZ_OPENLAW_KEY` | ຄຳຕັດສິນຂອງສານນິວຊີແລນຈາກ OpenLaw NZ (ບໍ່ເປັນທາງການ; ເງື່ອນໄຂຂອງ OpenLaw ໃຊ້ໄດ້; ການນຳໃຊ້ບໍ່ແມ່ນການຄ້າ). ສຳເນົາສິ້ນສຸດໃນເດືອນມັງກອນ 2024 (ການອຸທອນ ACC ຢູ່ສານເມືອງ: ສິງຫາ 2019) | ຄຳຕັດສິນຂອງສານນິວຊີແລນຖືກປິດ. |
| `WLM_US_NY_KEY` | ນິຕິກຳຂອງນິວຢອກ (NYS Laws) ຈາກເວັບໄຊ NY Senate Open Legislation, legislation.nysenate.gov | ນິວຢອກຍັງຕອບຈາກບັນທຶກຂອງ Lexifina (ບໍ່ແມ່ນຜູ້ເຜີຍແຜ່ທາງການ ແລະ ອາດຊ້າກວ່າ). |

ກະແຈເປັນທາງເລືອກ. ທ່ານສາມາດເພີ່ມພວກມັນໃນພາຍຫຼັງ.

## ການເພີ່ມກະແຈ

**ດ້ວຍໂປຣແກຣມຕິດຕັ້ງ.** ເມື່ອຕັ້ງຄ່າ Fontes ແລ້ວ, ໂປຣແກຣມຕິດຕັ້ງຈະສະເໜີໃຫ້ເພີ່ມກະແຈ. ໃນ Mac, ຄລິກ
**ເພີ່ມກະແຈ**, ຫຼື **ສຳເລັດ** ເພື່ອຂ້າມ; ໃນ Windows, ຕອບຄຳຖາມ (ກົດ Enter ເພື່ອຂ້າມ). ເພື່ອເພີ່ມ ຫຼື
ປ່ຽນກະແຈໃນພາຍຫຼັງ, ແລ່ນ **Add or change keys**:

- Mac: ເປີດແອັບ Fontes Installer ອີກຄັ້ງ ແລ້ວເລືອກ **ເພີ່ມ ຫຼື ປ່ຽນກະແຈ**.
- Windows: ເປີດ Start menu ແລ້ວ **Fontes** → **ເພີ່ມ ຫຼື ປ່ຽນກະແຈ**.

ສິ່ງທີ່ທ່ານພິມຈະຖືກເຊື່ອງໄວ້. ສຳລັບແຕ່ລະກະແຈ: ວາງມັນ, ກົດ Enter ເພື່ອຮັກສາຄ່າທີ່ມີຢູ່, ຫຼື ພິມ `-` ເພື່ອ
ລຶບມັນອອກ. ກະແຈຈະເຂົ້າໄປໃນທຸກແອັບທີ່ມີ Fontes ແລ້ວ.

**ດ້ວຍສ່ວນຂະຫຍາຍ Claude Desktop (.mcpb).** ເປີດ Claude > Settings > Extensions > Fontes ແລະ
ຕື່ມຂໍ້ມູນໃສ່ຊ່ອງຕ່າງໆ. ທຸກຊ່ອງເປັນທາງເລືອກ.

**ດ້ວຍມື.** ເພີ່ມຕົວແປໃສ່ບລັອກ `env` ຂອງລາຍການ `fontes` ໃນການຕັ້ງຄ່າ MCP ຂອງແອັບທ່ານ:

```json
"fontes": {
  "command": "...",
  "args": ["..."],
  "env": { "WLM_US_GOVINFO_KEY": "your-key" }
}
```

ເລີ່ມແອັບຄືນໃໝ່ ຫຼັງຈາກການປ່ຽນແປງໃດໆ.

## ຝຣັ່ງ: PISTE (ຟຣີ)

1. ສ້າງບັນຊີທີ່ [piste.gouv.fr](https://piste.gouv.fr). ນີ້ໝາຍເຖິງການຍອມຮັບເງື່ອນໄຂຂອງ PISTE (CGU).
2. ໄປທີ່ API > **Consentement CGU API**. ຍອມຮັບເງື່ອນໄຂສຳລັບ **JUDILIBRE** ແລະ **Légifrance** (production).
3. ສ້າງ **production application**. `APP_SANDBOX` ທີ່ຖືກສ້າງໃຫ້ທ່ານ ບໍ່ສາມາດເຂົ້າເຖິງ production ໄດ້.
   ພາຍໃຕ້ "Modifier l'application", ໝາຍຕິກ **JUDILIBRE (production)** ແລະ **Légifrance (production)**, ແລ້ວນຳໃຊ້.
4. ເປີດແຖບ **Authentification** ຂອງແອັບ. ສຳເນົາ `client_id` ແລະ `client_secret`.
5. ແລ່ນ **Add or change keys** ແລ້ວວາງພວກມັນ.

ເງື່ອນໄຂ, ໂດຍຫຍໍ້:

- ຂໍ້ມູນ: Licence Ouverte / Etalab 2.0. ອະນຸຍາດໃຫ້ນຳໃຊ້ຄືນ, ລວມທັງການນຳໃຊ້ຄືນເພື່ອການຄ້າ, ໂດຍມີການລະບຸແຫຼ່ງທີ່ມາ.
- ຢ່າເຜີຍແຜ່ ຫຼື ແບ່ງປັນຂໍ້ມູນປະຈຳຕົວຂອງທ່ານ. ແຈ້ງ PISTE ຖ້າພວກມັນຮົ່ວໄຫຼ.
- API ຂອງ Légifrance ເປັນບໍລິການເບຕ້າ. ມັນອາດຖືກໂຈະ, ແລະ ມັນມີໂຄຕ້າ (ຕໍ່ວິນາທີ, ນາທີ ແລະ ມື້).
- ເນື້ອໃນຂອງ Légifrance ບໍ່ແມ່ນສະບັບທີ່ແທ້ຈິງ. ມີພຽງ PDF ຂອງ Journal officiel ທີ່ມີລາຍເຊັນເທົ່ານັ້ນທີ່ແທ້ຈິງ.
- Judilibre: ຢ່າໃຊ້ຊື່ຂອງຜູ້ພິພາກສາ ຫຼື ເລຂາສານ ເພື່ອປະເມີນ, ປຽບທຽບ ຫຼື ຄາດຄະເນວຽກຂອງພວກເຂົາ
  (Code de l'organisation judiciaire art. L111-13; ເປັນການກະທຳຜິດທາງອາຍາ).
- Judilibre: ປະຕິບັດຕາມ GDPR. ຢ່າພະຍາຍາມລະບຸຕົວຕົນຂອງຄູ່ຄວາມຄືນ.

ໂຄຕ້າຂອງທ່ານຢູ່ໃນ PISTE ພາຍໃຕ້ API Sélectionnées > Actions > Consulter les quotas.

## ສະຫະລັດ: api.data.gov (ຟຣີ)

1. ໄປທີ່ [govinfo.gov/api-signup](https://www.govinfo.gov/api-signup) (ກະແຈສະແດງເທິງໜ້າຈໍ)
   ຫຼື [api.data.gov/signup](https://api.data.gov/signup/) (ກະແຈຖືກສົ່ງທາງອີເມວໃຫ້ທ່ານ).
2. ໃສ່ຊື່ ແລະ ອີເມວຂອງທ່ານ. ຊ່ອງ "how will you use it" ເປັນທາງເລືອກ.
3. ສຳເນົາກະແຈ 40 ຕົວອັກສອນ.
4. ແລ່ນ **Add or change keys** ແລ້ວວາງມັນເປັນກະແຈຂອງສະຫະລັດ.

ເງື່ອນໄຂ, ໂດຍຫຍໍ້:

- ດ້ວຍກະແຈຂອງທ່ານເອງ, govinfo ອະນຸຍາດເຖິງ 36,000 ຄຳຂໍຕໍ່ຊົ່ວໂມງ.
- ພວກເຮົາບໍ່ພົບເງື່ອນໄຂການບໍລິການສະເພາະຂອງ API (api.data.gov/terms/ ບໍ່ມີຢູ່). ຍັງບໍ່ໄດ້ຢືນຢັນ.
  ເບິ່ງ [ນະໂຍບາຍຂອງ govinfo](https://www.govinfo.gov/about/policies) ແລະ
  [ນະໂຍບາຍຄວາມເປັນສ່ວນຕົວຂອງ data.gov](https://data.gov/privacy-policy/).
- ເກັບກະແຈໄວ້ກັບຕົວທ່ານເອງ.

## ສານລັດຂອງສະຫະລັດ: CourtListener (ຟຣີ)

CourtListener ດຳເນີນງານໂດຍ [Free Law Project](https://free.law) ເຊິ່ງເປັນອົງການບໍ່ຫວັງຜົນກຳໄລ ທີ່ເກັບກຳຄຳພິພາກສາຂອງສານສະຫະລັດມາຕັ້ງແຕ່ປີ 2010 ແລະ ເຮັດໃຫ້ທຸກຄົນໃຊ້ໄດ້ຟຣີ. ຕາມການນັບຂອງຕົນເອງ ມັນມີຄຳຕັດສິນຫຼາຍກວ່າເກົ້າລ້ານສະບັບ. ມັນບໍ່ແມ່ນແຫຼ່ງທາງການ: ສານເປັນຜູ້ເຜີຍແຜ່ຄຳພິພາກສາຂອງຕົນເອງ ແລະ CourtListener ເກັບກຳມາຈາກເວັບໄຊຂອງສານ ແລະ ລາຍງານກົດໝາຍທີ່ສະແກນໄວ້. ທຸກຄຳຕອບຂອງ Fontes ທີ່ມາຈາກມັນລະບຸເລື່ອງນີ້. Fontes ບໍ່ມີສ່ວນກ່ຽວຂ້ອງກັບ Free Law Project.

1. ສ້າງບັນຊີຟຣີທີ່ [courtlistener.com](https://www.courtlistener.com/sign-in/).
2. ເປີດໂປຣໄຟລ໌ຂອງທ່ານ ແລະ ສຳເນົາ API token ຂອງທ່ານ.
3. ແລ່ນ **Add or change keys** ແລ້ວວາງມັນເປັນກະແຈ CourtListener.

ເງື່ອນໄຂ, ໂດຍຫຍໍ້ ([ເງື່ອນໄຂເຕັມ](https://wiki.free.law/c/terms/courtlistener/courtlistenercom-terms-of-service-and-policies)):

- token ເປັນຂອງທ່ານຜູ້ດຽວ: ຢ່າແບ່ງປັນ, ຢ່າລວມໃຊ້ ຫຼື ຂາຍຕໍ່, ແລະ ຢ່າໃຊ້ຫຼາຍບັນຊີ.
- ທ່ານຮັບຜິດຊອບຕໍ່ສິ່ງທີ່ແອັບ AI ເຮັດດ້ວຍ token ຂອງທ່ານ.
- ຢ່ານຳສະເໜີການວິເຄາະຂອງ AI ຕໍ່ຂໍ້ມູນຂອງພວກເຂົາ ວ່າຜະລິດ, ຮັບຮອງ ຫຼື ກວດສອບໂດຍ Free Law Project.
- ບັນຊີຟຣີອະນຸຍາດ 5 ຄຳຂໍຕໍ່ນາທີ, 50 ຕໍ່ຊົ່ວໂມງ ແລະ 125 ຕໍ່ມື້. ການຄົ້ນຫາໜຶ່ງຄັ້ງນັບເປັນໜຶ່ງຄຳຂໍ; ການເປີດຄຳຕັດສິນໜຶ່ງສະບັບນັບເປັນສອງ. ການເປັນສະມາຊິກ Free Law Project ເພີ່ມຂີດຈຳກັດ.
- CourtListener ບໍ່ຮັບປະກັນຄວາມຖືກຕ້ອງ. ກວດສອບຄຳພິພາກສາກັບສຳເນົາຂອງສານກ່ອນທ່ານອີງໃສ່ມັນ.

## ນິວຊີແລນ: Parliamentary Counsel Office (ຟຣີ)

ດ້ວຍກະແຈນີ້, ນິຕິກຳຂອງນິວຊີແລນ (ກົດໝາຍ ແລະ ລະບຽບ) ຖືກອ່ານຈາກຜູ້ເຜີຍແຜ່ທາງການ legislation.govt.nz. ຖ້າບໍ່ມີ, ນິວຊີແລນຍັງຕອບຈາກບັນທຶກຂອງ Lexifina ເໝືອນເດີມ.

1. ສົ່ງອີເມວຫາ contact@pco.govt.nz ພ້ອມຊື່ຂອງທ່ານ ແລະ ເຫດຜົນທີ່ທ່ານຕ້ອງການກະແຈ (ຕົວຢ່າງ "ການຄົ້ນຄວ້າກົດໝາຍດ້ວຍຜູ້ຊ່ວຍ AI").
2. ກະແຈມາທາງອີເມວ. ກະແຈຂອງຜູ້ດູແລລະບົບມາພາຍໃນສອງວັນ; ນັ້ນບໍ່ແມ່ນການຮັບປະກັນ.
3. ເມື່ອໃຊ້ມັນ ທ່ານຕົກລົງຕາມ[ເງື່ອນໄຂການນຳໃຊ້ API](https://legislation.govt.nz/learn-more/legislation-data/api-terms-of-use/) ຂອງ PCO.
4. ແລ່ນ **Add or change keys** ແລ້ວວາງມັນເປັນກະແຈນິວຊີແລນ.

ເງື່ອນໄຂ, ໂດຍຫຍໍ້:

- ກະແຈເປັນຂອງສ່ວນຕົວ: ຢ່າແບ່ງປັນມັນ ແລະ ຢ່າລວມມັນກັບຊອບແວສຳລັບຄົນອື່ນ.
- ຂີດຈຳກັດແມ່ນ 10,000 ຄຳຮ້ອງຕໍ່ມື້ຕໍ່ກະແຈ (ຈະຣີເຊັດເທື່ອທ່ຽງຄືນຕາມເວລານິວຊີແລນ), ແລະ 2,000 ຄຳຮ້ອງຕໍ່ທີ່ຢູ່ IP ໃນ 5 ນາທີ.
- ນິຕິກຳຮອງທີ່ອົງການ (ບໍ່ແມ່ນ PCO) ເຜີຍແຜ່ມາຈາກບໍລິການທົດລອງ ແລະ ອາດບໍ່ຖືກຕ້ອງ ຫຼື ບໍ່ສົມບູນ (ຂໍ້ 8). Fontes ລາຍຊື່ເຄື່ອງມືດັ່ງກ່າວພ້ອມລິ້ງ. ມັນອ່ານສະເພາະເມື່ອຂໍ້ຄວາມຢູ່ໃນ legislation.govt.nz ແລະ ບອກດ້ວຍຄຳເຕືອນ; ເມື່ອຂໍ້ຄວາມຢູ່ໃນເວັບໄຊຂອງອົງການເອງ, ມັນສະແດງສະເພາະລິ້ງ ແລະ ບໍ່ອ່ານ.
- ດ້ວຍກະແຈ, Fontes ຍັງອ່ານສະບັບເກົ່າຈາກເວັບໄຊທາງການ: ສົ່ງ `date` ໄປຫາ `get_legislation_provision`, `get_legislation_text` ຫຼື `get_legislation_toc`. `get_law_on_date` ແລະ `get_law_history` ຍັງໃຊ້ບັນທຶກຂອງ Lexifina.
- ກະແຈຖືກສົ່ງພຽງແຕ່ໄປ `api.legislation.govt.nz` ແລະ `www.legislation.govt.nz`, ໃນ header, ຜ່ານ https. ມັນບໍ່ຖືກສົ່ງໄປທີ່ຢູ່ອື່ນ, ເຖິງແມ່ນຫຼັງການ redirect.

## ນິວຢອກ: Open Legislation (ຟຣີ)

ນິວຢອກຕ້ອງການກະແຈຟຣີຂອງທ່ານເອງ. ດ້ວຍກະແຈນີ້, ກົດໝາຍຂອງນິວຢອກ (NYS Laws) ຖືກອ່ານຈາກເວັບໄຊ NY Senate Open Legislation, legislation.nysenate.gov. ຖ້າບໍ່ມີ, ນິວຢອກຍັງຕອບຈາກບັນທຶກຂອງ Lexifina ຕໍ່ໄປ.

1. ຂໍກະແຈຟຣີຂອງທ່ານເອງຈາກເວັບໄຊ NY Senate Open Legislation (legislation.nysenate.gov).
2. ແລ່ນ **Add or change keys** ແລ້ວວາງມັນເປັນກະແຈນິວຢອກ.

ສິ່ງທີ່ຄວນຮູ້:

- ກະແຈຖືກສົ່ງໃນທີ່ຢູ່ເວັບ (URL query) ໄປ legislation.nysenate.gov (ເປັນວິທີດຽວທີ່ API ລະບຸໄວ້ໃນເອກະສານ). ມັນບໍ່ຖືກສົ່ງໄປທີ່ຢູ່ອື່ນ, ເຖິງແມ່ນຫຼັງການ redirect.
- ຜູ້ດູແລ Fontes ໄດ້ອ່ານໜ້າເງື່ອນໄຂຂອງນິວຢອກໃນວັນທີ 2026-12-02 ແລະ ບໍ່ພົບສິ່ງໃດທີ່ຈຳກັດການນຳໃຊ້ນີ້.

## ກະແຈຖືກເກັບໄວ້ຢູ່ໃສ

- **ໂປຣແກຣມຕິດຕັ້ງ ຫຼື ດ້ວຍມື:** ເປັນຂໍ້ຄວາມທຳມະດາ ໃນໄຟລ໌ການຕັ້ງຄ່າ MCP ຂອງແຕ່ລະແອັບ, ໃນບລັອກ `env` ຂອງ
  ລາຍການ `fontes`. ຜູ້ໃດກໍຕາມທີ່ສາມາດອ່ານໄຟລ໌ຜູ້ໃຊ້ຂອງທ່ານ ກໍສາມາດອ່ານກະແຈໄດ້.
  - Claude Desktop: `~/Library/Application Support/Claude/claude_desktop_config.json` (Mac),
    `%APPDATA%\Claude\claude_desktop_config.json` (Windows)
  - Claude Code: `~/.claude.json`
  - Codex: `~/.codex/config.toml`
  - Cursor: `~/.cursor/mcp.json`
  - VS Code (Copilot): `~/.copilot/mcp-config.json`
  - Windsurf: `~/.config/devin/mcp_config.json` ຫຼື `~/.codeium/windsurf/mcp_config.json`
    (Windows: `%APPDATA%\devin\mcp_config.json`)
  - Gemini CLI: `~/.gemini/settings.json`
  - Zed: `~/.config/zed/settings.json` (Windows: `%APPDATA%\Zed\settings.json`)
  - LM Studio: `~/.lmstudio/mcp.json`
  - Cline: `~/.cline/data/settings/cline_mcp_settings.json`
- **ສ່ວນຂະຫຍາຍ Claude Desktop (.mcpb):** Claude ເກັບຊ່ອງເຫຼົ່ານີ້ໄວ້ໃນການຕັ້ງຄ່າຂອງມັນ ແລະ ປົກປ້ອງພວກມັນ
  ດ້ວຍບ່ອນເກັບຂໍ້ມູນທີ່ປອດໄພຂອງລະບົບທ່ານ (Keychain ໃນ Mac, Credential Manager ໃນ Windows).

ກ່ອນການປ່ຽນແປງແຕ່ລະຄັ້ງ, ໂປຣແກຣມຕິດຕັ້ງບັນທຶກສຳເນົາຂອງໄຟລ໌ການຕັ້ງຄ່າໄວ້ຂ້າງໆ
(`<file>.fontes-backup-<time>`). ສຳເນົາທີ່ສ້າງຂຶ້ນຫຼັງຈາກທ່ານເພີ່ມກະແຈແລ້ວ ກໍມີກະແຈຢູ່ນຳ. ລຶບ
ສຳເນົາເກົ່າທີ່ທ່ານບໍ່ຕ້ອງການ.

## ການປ່ຽນ ຫຼື ລຶບກະແຈ

- ແລ່ນ **Add or change keys**. ວາງກະແຈໃໝ່ເພື່ອແທນທີ່ມັນ, ຫຼື ພິມ `-` ເພື່ອລຶບມັນອອກ.
- ຫຼື ແກ້ໄຂບລັອກ `env` ດ້ວຍມື ແລ້ວເລີ່ມແອັບຄືນໃໝ່.
- ການຖອນ Fontes ອອກ ຈະລຶບລາຍການທັງໝົດຂອງມັນ, ລວມທັງກະແຈ. ມັນບໍ່ລຶບສຳເນົາສຳຮອງ.
- ຖ້າກະແຈຮົ່ວໄຫຼ, ໃຫ້ແທນທີ່ມັນຢູ່ທີ່ແຫຼ່ງນຳ: ໃນ PISTE, ສ້າງຂໍ້ມູນປະຈຳຕົວໃໝ່ສຳລັບແອັບຂອງທ່ານ;
  ສຳລັບ api.data.gov, ສະໝັກເອົາກະແຈໃໝ່.

## ຂໍ້ຄວາມທີ່ທ່ານອາດເຫັນ

| ຂໍ້ຄວາມ | ຄວາມໝາຍ |
|---|---|
| `France needs a free PISTE key: set WLM_FR_PISTE_CLIENT_ID and WLM_FR_PISTE_CLIENT_SECRET.` | ບໍ່ມີກະແຈຂອງຝຣັ່ງ. ເພີ່ມມັນ. |
| `Inactive: needs a free PISTE account. ...` (ໃນ `list_jurisdictions`) | ຄືກັນ. |
| `PISTE refused the client credentials ...` | ID ຫຼື secret ຜິດ ຫຼື ໃຊ້ບໍ່ໄດ້ອີກແລ້ວ. ສຳເນົາທັງສອງອີກຄັ້ງຈາກແຖບ Authentification. |
| `PISTE denied access to the ... API: subscribe the application to ... and accept its CGU on piste.gouv.fr.` | ແອັບຂອງທ່ານບໍ່ໄດ້ສະໝັກໃຊ້ API ນັ້ນ, ຫຼື ທ່ານຍັງບໍ່ໄດ້ຍອມຮັບເງື່ອນໄຂຂອງມັນ. ເບິ່ງຂັ້ນຕອນທີ 2 ແລະ 3. |
| `Using govinfo DEMO_KEY (about 10 searches/day per IP) ...` | ບໍ່ມີກະແຈຂອງສະຫະລັດ. ການຄົ້ນຫາເຮັດວຽກໄດ້ສອງສາມຄັ້ງຕໍ່ມື້. |
| `govinfo rate limit reached (Retry-After ...). DEMO_KEY allows only about 10 searches a day per IP ...` | ກະແຈສາທິດຖືກໃຊ້ໝົດແລ້ວ. ເພີ່ມກະແຈຂອງທ່ານເອງ. |
| `govinfo refused the API key (WLM_US_GOVINFO_KEY).` | ກະແຈຜິດ, ຫຼື ຍັງບໍ່ໄດ້ຢືນຢັນຈາກອີເມວ. |
| `New Zealand Legislation refused the API key in WLM_NZ_LEGISLATION_KEY ...` | ກະແຈຫາຍໄປ, ຜິດ ຫຼື ຖືກຖອນແລ້ວ. ສຳເນົາໃໝ່ ຫຼື ຖາມ contact@pco.govt.nz. |
| `The value in WLM_NZ_LEGISLATION_KEY is not a valid API key ...` | ກະແຈມີຊ່ອງຫວ່າງ ຫຼື ຕົວອັກສອນອື່ນທີ່ກະແຈບໍ່ຄວນມີ. ວາງໃໝ່ໂດຍບໍ່ມີຂໍ້ຄວາມເພີ່ມ. |
| `The New Zealand Legislation website's firewall (AWS WAF) answered with a challenge or block ...` | ເວັບໄຊຕ໌ປະຕິເສດຄຳຮ້ອງ. Fontes ບໍ່ຫຼີກລ່ຽງມັນ; ເປີດໜ້ານັ້ນໃນບຣາວເຊີ. |
| `New Zealand Legislation's daily limit for this key (10,000 requests) is reached ...` | ລໍຖ້າຈົນເຖິງເທ່ຍຄືນຕາມເວລານິວຊີແລນ. |

ຄ່າທີ່ຫວ່າງເປົ່າຖືວ່າບໍ່ມີກະແຈ.

## ການອະນຸຍາດ (WLM_PERMITTED)

ນີ້ບໍ່ແມ່ນກະແຈ API, ແລະ ໂປຣແກຣມຕິດຕັ້ງບໍ່ໄດ້ຕັ້ງມັນ. **ຕັ້ງມັນ ກໍຕໍ່ເມື່ອທ່ານເອງມີ
ການອະນຸຍາດນັ້ນເທົ່ານັ້ນ.**

ບາງແຫຼ່ງຖືກປິດເປັນຄ່າເລີ່ມຕົ້ນ ເພາະເງື່ອນໄຂທີ່ຂຽນໄວ້ຂອງພວກມັນຫ້າມການໃຊ້ແບບອັດຕະໂນມັດໂດຍບໍ່ມີການອະນຸຍາດ. ຖ້າທ່ານມີການອະນຸຍາດຈາກຜູ້ເຜີຍແຜ່, ໃຫ້ເປີດແຫຼ່ງໂດຍເພີ່ມລະຫັດຂອງມັນເຂົ້າ `WLM_PERMITTED` ຄັ່ນດ້ວຍເຄື່ອງໝາຍຈຸດ ໃນ block `env`: `"WLM_PERMITTED": "in,de"`.

| ລະຫັດ | ແຫຼ່ງ |
|---|---|
| `az` | ອາເຊີໄບຈານ: e-qanun.az (ກະຊວງຍຸຕິທຳ) |
| `bh` | ບາເຣນ: Legislation and Legal Opinion Commission (lloc.gov.bh) |
| `co` | ໂຄລົມເບຍ: Función Pública, Gestor Normativo (ນິຕິກຳສະບັບລວມ) |
| `de` | ເຢຍລະມັນ: NeuRIS (ປະຕູຂໍ້ມູນກົດໝາຍລັດຖະບານກາງ, ບໍລິການທົດລອງ) |
| `difc` | Dubai International Financial Centre Courts (difccourts.ae) |
| `gr` | ກຣີກ: National Printing Office, ການຄົ້ນຫາ Government Gazette (search.et.gr) |
| `mu` | ມໍຣິຊຽດ: ສານສູງສຸດ (supremecourt.govmu.org) |
| `sg` | ສິງກະໂປ: ຄຳພິພາກສາຂອງສານ (elitigation.sg) |

ຖ້າບໍ່ມີການອະນຸຍາດ, Fontes ຈະບອກວ່າ: `Off by default (<code>): the written terms of ... forbid
automated use without the operator's permission.`
