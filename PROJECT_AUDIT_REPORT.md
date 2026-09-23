## 1. Şərti İndikatorlar və Ümumi Müqayisə Cədvəli

| Modul / Tələb | Texniki Sənəd Tələbi | Kod Bazası Vəziyyəti | Status |
| :--- | :--- | :--- | :---: |
| **FR-01: Auth & JWT** | Email/Parol qeydiyyat, bcrypt hash, JWT | Tam reallaşdırılıb (`auth.py`, `security.py`) | ✅ Tam |
| **FR-02 & FR-13: Catalog & Search** | Keyword, Category, Level axtarış və filter | Tam reallaşdırılıb (`courses.py`, `CourseFilterBar.tsx`) | ✅ Tam |
| **FR-03: Course Enrollment** | Tələbənin kursa yazılması | Reallaşdırılıb (`enrollments.py`) | ✅ Tam |
| **FR-04: Lesson Materials** | Modul/Dərs yaratma (video, pdf, text) | Tam reallaşdırılıb (`modules.py`, `lessons.py`) | ✅ Tam |
| **FR-05 & FR-06: Assignments & Grading** | Tapşırıq yaratma, təhvil, qiymətləndirmə | Tam reallaşdırılıb (`assignments.py`) | ✅ Tam |
| **FR-07: Notifications** | Yeni dərs, deadline, qiymət bildirişləri | **Qismən**. Yalnız tapşırıq qiymətləndiriləndə bildiriş yaradılır | ⚠️ Yarımçıq |
| **FR-08 & FR-09: Admin Panel & Stats** | İstifadəçi, Kurs, Kateqoriya idarəetməsi və Statistika | Reallaşdırılıb (`admin.py`, `categories.py`) | ✅ Tam |
| **FR-10: Profile Management** | Profil məlumatlarının yenilənməsi | Tam reallaşdırılıb (`users.py`, `ProfileForm.tsx`) | ✅ Tam |
| **FR-11: Certificate System** | 100% progress zamanı PDF yaratma və yükləmə | **Qismən**. PDF yaranır, lakin Kurs detal səhifəsində düymə yoxdur | ⚠️ Yarımçıq |
| **FR-12: Quiz System** | Avtomatik yoxlanan quizlər | **Qismən**. `timeLimit` mexanizmi işləmir | ⚠️ Yarımçıq |
| **Redis Cache Strategy** | Course, Search və Admin stats cachi | **Qismən**. İstifadəçi qeydiyyatında admin cache invalidation unudulub | ⚠️ Məntiq Xətası |
| **Progress Formula** | Completed Lessons / Total Lessons * 100 | **Qismən**. Yeni dərs əlavə olunduqda mövcud progress yenilənmir | ⚠️ Məntiq Xətası |

---

## 2. Əksik Və Ya Çatışmayan Funksionallıqlar (Missing / Incomplete Features)

### 2.1. Quiz Taymer / Vaxt Məhdudiyyəti Mexanizmi (`timeLimit`)
* **Texniki Sənəd Tələbi (Bölmə 9 & 21.2):** Quiz entity daxilində `timeLimit` (dəqiqə ilə) sahəsi var və müəllim optional vaxt limiti təyin edə bilər.
* **Kod Vəziyyəti:** 
  * Backend `Quiz` modelində və `QuizCreate` schemasında `time_limit` saxlanılır.
  * Lakin backend-in `/api/quizzes/{id}/submit` endpoint-ində tələbənin testi neçə dəqiqəyə bitirdiyini yoxlayan heç bir məntiq **YOXDUR**.
  * Frontend `TakeQuizPage` (`/student/quizzes/[id]/page.tsx`) səhifəsində vaxtı sayan taymer (countdown timer) və vaxt bitəndə testi avtomatik göndərən mexanizm **YOXDUR**.
* **Təsir:** Müəllim 10 dəqiqəlik quiz yaratsa da, tələbə testi günlərlə açıq saxlayıb cavablandıra bilər.

### 2.2. Avtomatik Bildirişlərin (Notifications) Tam Əhatə Edilməməsi
* **Texniki Sənəd Tələbi (Bölmə 6 FR-07):** Yeni dərs, deadline, qiymət və elanlar üçün sistemdaxili bildiriş göstərilməlidir.
* **Kod Vəziyyəti:** 
  * Yalnız müəllim tapşırığı qiymətləndirəndə (`assignments.py` -> `grade_submission`) `Notification` obyekt yaradılır.
  * Müəllim **yeni dərs əlavə etdikdə** (`lessons.py` -> `create_lesson`), **yeni tapşırıq yaradıldıqda** (`assignments.py` -> `create_assignment`) və ya **yeni quiz yerləşdirildikdə** (`quizzes.py` -> `create_quiz`) kursa yazılmış tələbələr üçün bildiriş **yaradılmır**.
* **Təsir:** Tələbələr yeni əlavə olunan dərslər və ya son tarixlər haqqında xəbərdar olmurlar.

### 2.3. Admin Settings Səhifəsinin Boş Olması
* **Texniki Sənəd Tələbi (Bölmə 11):** Admin dashboard daxilində `Settings` səhifəsi tələb olunur.
* **Kod Vəziyyəti:** `frontend/app/admin/settings/page.tsx` faylında yalnız placeholder mətn yerləşdirilib ("More settings coming soon..."). Sistem səviyyəli parametrləri idarə etmək üçün interfeys yoxdur.

---

## 3. Məntiq Xətaları və Biznes Qaydaları Uyuşmazlıqları (Logic Bugs & Business Logic Errors)

### 3.1. Yeni Dərs Əlavə Edildikdə Tələbə Progress-inin Yenilənməməsi
* **Biznes Qaydası (Bölmə 13 & 14):** `Progress = (Completed Lessons / Total Lessons) * 100`.
* **Kod Vəziyyəti (`lessons.py` & `progress.py`):**
  * Tələbə dərsi bitirəndə (`complete_lesson`) progress yenidən hesablanır.
  * Lakin müəllim kursa yeni dərs əlavə etdikdə (`create_lesson`), `recalculate_progress` funksiyası çağırılmır.
* **Problem Ssenarisi:** Kursda 1 dərs var idi, tələbə onu tamamladı və progress `100%` oldu. Müəllim 2-ci dərsi əlavə edir (`Total Lessons = 2`). Tələbənin bazadakı `progress` dəyəri yenə `100%` olaraq qalır, halbuki real göstərici `50%` olmalıdır.

### 3.2. Yeni İstifadəçi Qeydiyyatında Admin Cache Invalidation-ın Olmaması
* **Texniki Sənəd Tələbi (Bölmə 22.2):** Dashboard statistics cache: `Total Users`, `Total Students`, `Total Teachers` kimi göstəricilər Redis-də saxlanılır və istifadəçi qeydiyyatında cache təmizlənməlidir.
* **Kod Vəziyyəti (`auth.py` -> `register`):**
  * Qeydiyyat endpoint-ində `invalidate_admin_stats_cache()` çağırılmır.
  * Yeni istifadəçi qeydiyyatdan keçdikdən dərhal sonra Admin paneldə statistikaya baxıldıqda Redis TTL (30 saniyə) bitənə qədər köhnə istifadəçi sayı göstərilir.

### 3.3. Tapşırıq Qiymətinin Progress-ə Daxil Edilməməsi Uyuşmazlığı
* **Biznes Qaydası (Bölmə 14):** *"Progress dərs tamamlandıqca və tapşırıq nəticələri daxil olduqca yenilənməlidir."*
* **Kod Vəziyyəti (`progress.py` & `assignments.py`):**
  * Progress hesablama mexanizmi yalnız `Completed Lessons / Total Lessons * 100` düsturunu istifadə edir (Bölmə 13-ə uyğun).
  * `grade_submission` endpoint-ində progress yenilənmir və tapşırıq nəticələri faiz göstəricisinə heç bir təsir göstərmir. Bu, Bölmə 14-dəki mətn ilə düstur arasında ziddiyyətdir.

### 3.4. Quiz Cavablarının Natamam Təhvil Edilməsi (Partial Submit)
* **Kod Vəziyyəti (`quizzes.py` -> `submit_quiz`):**
  * Backend göndərilən sual ID-lərinin quiz-ə aid olub-olmadığını yoxlayır, lakin bütün sualların cavablandırıldığını mütləq şərt kimi tələb etmir.
  * Frontend hissəsi bütün sualların seçilməsini məcbur edir, lakin API səviyyəsində yarımçıq cavab göndərildikdə backend xəta vermir və cavablandırılmayan suallara avtomatik 0 bal yazır.

---

## 4. Qoşulmamış və Yarımçıq İnteqrasiyalar (Unconnected Components)

### 4.1. Tələbə Kurs Detalları Səhifəsində Sertifikat Alınması Düyməsinin Olmaması
* **Mövcud Vəziyyət:**
  * Tələbə `Student Dashboard` (`/student`) səhifəsində 100% progress olduqda "Get certificate" düyməsini görür və PDF yükləyə bilir.
  * Lakin Tələbə Kursun Dərs İzləmə Səhifəsində (`/student/courses/[id]`) progress 100%-ə çatdıqda sertifikatı tələb etmək və ya endirmək üçün düymə qoşulmayıb.

### 4.2. Qeydiyyatdan Keçməmiş İstifadəçi Üçün Quiz Məlumatlarının Gizlədilməsi
* **Mövcud Vəziyyət:**
  * İctimai Kurs Detalları səhifəsində (`/courses/[id]`) kursun dərsləri və modulları görünür, lakin kursa aid testlərin/quizlərin olub-olmadığı göstərilmir. Quizlər yalnız tələbə kursa yazıldıqdan sonra tələbə panelində görünür.

---

## 5. Tövsiyələr və Düzəliş Fəaliyyət Planı (Action Plan)

Aşkar edilmiş əksiklikləri və məntiq xətalarını aradan qaldırmaq üçün aşağıdakı addımların icrası tövsiyə olunur:

1. **Dərs Əlavə Edildikdə Progress Recalculation:**
   * `backend/app/routers/lessons.py` daxilində `create_lesson` funksiyasına həmin kurs üzrə bütün aktiv `Enrollment` obyektlərinin progress-ini yenidən hesablayan məntiq əlavə edilməlidir.
2. **Quiz Taymer Və Vaxt Limitinin İnteqrasiyası:**
   * Frontend `TakeQuizPage` komponentinə `quiz.timeLimit` olduqda geri sayan taymer əlavə edilməli, vaxt bitdikdə avtomatik `submit` funksiyası çağırılmalıdır.
3. **Bildiriş (Notification) Generasiyasının Genişləndirilməsi:**
   * Yeni dərs və yeni tapşırıq yaradıldıqda kursun bütün tələbələrinə avtomatik `Notification` record-ları yaradan köməkçi funksiya yazılmalıdır.
4. **Qeydiyyatda Redis Cache Invalidation:**
   * `backend/app/routers/auth.py` içərisində `register` funksiyasına `invalidate_admin_stats_cache()` çağırışı əlavə olunmalıdır.
5. **Tələbə Kurs Detalları Səhifəsinə Sertifikat Düyməsinin Əlavəsi:**
   * `frontend/app/student/courses/[id]/page.tsx` səhifəsinə tələbənin progress-i 100% olduqda görünən "Download Certificate" düyməsi yerləşdirilməlidir.