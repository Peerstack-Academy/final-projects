## 1. İnteqrasiya Boşluqları və Əskik Funksionallıqlar (Gaps & Missing Features)

Aşağıdakı cədvəldə Texniki Sənəddə tələb olunan, lakin sistemdə əskik və ya tam inteqrasiya olunmamış funksiyalar xülasə edilmişdir:

| Modul / Tələb | Texniki Sənəd Tələbi | Hazırkı Vəziyyət | Status |
| :--- | :--- | :--- | :--- |
| **Scheduled Payments (Planlaşdırılmış Ödənişlər)** | Dövri ödənişlərin yaradılması və idarəsi (Bölmə 13). | Backend-də `/api/v1/scheduled-payments` modulu və `scheduledPaymentsService.ts` var, lakin **Frontend UI və Router-də səhifəsi YOXDUR**. | ❌ UI Əskikdir |
| **Two-Factor Auth (2FA / TOTP) Setup** | Müştərinin 2FA-nı aktivləşdirməsi/deaktiv etməsi. | Backend və `authService.ts` hazır daxil edilib, Login-də MFA pəncərəsi var, lakin `ProfilePage.tsx`-də **2FA-nı aktivləşdirmə (QR Code skan etmə) interfeysi YOXDUR**. | ❌ UI Əskikdir |
| **Admin Customer Creation** | Adminlərin yeni müştəri/istifadəçi hesabı yaratması (Bölmə 4.1). | Müştərilər yalnız özləri qeydiyyatdan keçə bilir (`/auth/register`). Admin panelində yeni müştəri yaratmaq üçün API (`POST /admin/customers`) və ya forma YOXDUR. | ❌ Əskikdir |
| **Admin Beneficiaries View** | Adminin bütün müştərilərin benefisiarlarına baxması (Bölmə 4.1). | Benefisiarlar yalnız müştəri marşrutunda (`/api/v1/beneficiaries`) var. Admin panelində benefisiarları görmək üçün endpoint və UI YOXDUR. | ❌ Əskikdir |
| **Admin Cards List View** | Bütün buraxılmış kartların Admin tərəfindən siyahılanması (Bölmə 4.1). | Admin kart yarada (`POST /admin/cards`) və bloklaya bilir, lakin sistemdəki bütün kartları siyahılamaq üçün endpoint (`GET /admin/cards`) və UI Cədvəli YOXDUR. | ❌ Əskikdir |
| **Admin Transaction Search by Reference** | Referans nömrəsinə görə tranzaksiya axtarışı (Bölmə 4.1). | Customer API-də `/transactions/search` var. Lakin `/api/v1/admin/transactions` endpoint-ində və `AdminTransactionsPage.tsx`-də referans axtarış sahəsi YOXDUR. | ⚠️ Hissəvi Əskikdir |
| **Customer Card Block Request** | Müştərinin itirilmiş kartı özünün bloklaması. | Müştəri kartlar səhifəsində (`CardsPage.tsx`) dondurma/bloklama düyməsi yoxdur, yalnız dondurulmuş statusu görür. | ⚠️ UI Məhduddur |

---

## 2. Detallı İnteqrasiya və Axtarış Xətalarının Təhlili

### 2.1. Planlaşdırılmış Ödənişlər (Scheduled Payments)
* **Problem:** Backend-də daxili dövri ödəniş servisi (`app/modules/scheduled_payments`) mövcud olmasına baxmayaraq, müştəri interfeysində bu funksiyanı idarə edəcək heç bir səhifə yoxdur.
* **Təsir:** İstifadəçi dövri ödənişlər (məsələn: hər ayın 1-i kommunal ödəniş və ya başqa hesaba köçürmə) təyin edə bilmir.
* **Həll Yolu:** `ScheduledPaymentsPage.tsx` komponenti yaradılmalı, `frontend/src/routes/router.tsx` faylına `/app/scheduled-payments` marşrutu əlavə edilməli və `CustomerLayout` navigasiya menyusuna daxil edilməlidir.

### 2.2. 2FA (TOTP) Qurulması İnterfeysi
* **Problem:** Backend-də `pyotp` dəstəyi ilə 2FA aktivləşdirmə, QR kod generasiyası və yoxlanılması kodlaşdırılıb. Login səhifəsi MFA tələb olunduqda 6 rəqəmli kodu soruşur. Lakin `ProfilePage.tsx` faylında istifadəçinin QR kodu görüb Google Authenticator / Authy tətbiqinə əlavə edə biləcəyi interfeys bölməsi unudulub.
* **Həll Yolu:** `ProfilePage.tsx`-ə "Two-Factor Authentication" bölməsi əlavə edilməli, `authService.setupTwoFactor()` çağırılaraq QR kod və base32 secret göstərilməli və təsdiq kodu ilə dərhal aktivləşdirilməlidir.

### 2.3. Admin Axtarış və Filtrləmə Məhdudiyyətləri
* **Problem:**
  1. `AdminCustomersPage.tsx`: Yalnız `status` (ACTIVE/BLOCKED) üzrə süzgəc var. Ad, Soyad, Email, Telefon və ya MTP/FIN (National ID) üzrə axtarış funksiyası yoxdur.
  2. `AdminAccountsPage.tsx`: Yalnız `status` üzrə süzgəc var. Hesab nömrəsi (`AZ...`) və ya müştəri ID-si ilə hesab tapmaq mümkün deyil.
  3. `AdminTransactionsPage.tsx`: Referans nömrəsi (`TXN-...`) ilə axtarış input-u yoxdur.
* **Həll Yolu:** Backend admin servisinin SQL sorğularına `ILIKE` / search parametrləri əlavə edilməli və Frontend Admin səhifələrində Axtarış (Search Input) sahələri yerləşdirilməlidir.

---

## 3. Biznes-Məntiq, Təhlükəsizlik və Data Modeli Analizi
1. **Admin Tranzaksiya Ləğvi (Reversal Mechanism):**
   - Tranzaksiya statusu enum-da `REVERSED` mövcuddur. Lakin səhvən və ya dələduzluq şübhəsi ilə edilən tranzaksiyanı admin tərəfindən `REVERSED` statusuna keçirib pulları geriyə balanslara qaytaran reversal endpoint-i və məntiqi yazılmayıb.
2. **Soft Delete Vizualizasiyası (Admin UI):**
   - Bazada `User`, `Customer`, `Beneficiary` modellərində `SoftDeleteMixin` (`is_deleted`, `deleted_at`) tətbiq olunub. Lakin Admin Paneli interfeysində silinmiş obyektləri görmək, arxivləmək və ya geri bərpa etmək (Restore) üçün heç bir imkan yaradılmayıb.
3. **Milli Şəxsiyyət Vəsiqəsi (National ID) Yoxlanışı:**
   - Qeydiyyat pəncərəsində `national_id` sahəsi istəyə bağlıdır (`nullable=True`). Bankçılıq tələblərinə əsasən identifikasiya üçün bu sahə məcburi və unikal olmalıdır.

---

## 4. Tövsiyələr və Fəaliyyət Planı (Actionable Roadmap)

Layihənin tam istehsalata hazır (production-ready) olması üçün aşağıdakı addımların atılması tövsiyə olunur:

### 🔴 Yüksək Prioritetli (İnteqrasiya və UI Tamamlama):
1. **Scheduled Payments UI:** `ScheduledPaymentsPage.tsx` səhifəsini yaratmaq və müştəri paneli menyusuna əlavə etmək.
2. **2FA Setup UI:** `ProfilePage.tsx` daxilində QR Kod göstərən və 2FA aktivləşdirən komponenti inteqrasiya etmək.
3. **Admin Axtarış Sahələri:** Admin Məhsul/Müştəri/Tranzaksiya səhifələrinə Referans nömrəsi, Ad/Soyad, Hesab nömrəsi üzrə Axtarış Input-larını daxil etmək.
4. **Admin Kartlar və Benefisiarlar Siyahısı:** `/api/v1/admin/cards` və `/api/v1/admin/beneficiaries` endpoint-lərini backend-ə əlavə edib Admin paneli interfeysində göstərmək.

### 🟡 Orta Prioritetli (Məntiq və Təhlükəsizlik Təkmilləşdirmələri):
1. **Admin Reversal API:** `POST /api/v1/admin/transactions/{id}/reverse` endpoint-ini yazaraq, ikiqat yazılışla əks tranzaksiya yaradaraq vəsaiti geriyə köçürmək.
2. **Müştəri Kart Bloklama:** Müştərinin `CardsPage.tsx` üzərindən dondurma/bloklama sorğusu göndərə bilməsi üçün backend və frontend-ə `POST /api/v1/cards/{id}/block` imkanı yaratmaq.
3. **National ID Validation:** `RegisterCustomerRequest` daxilində `national_id` sahəsini məcburi (required) etmək.