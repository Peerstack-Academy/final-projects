Online Learning System
Technical Documentation
Field
Description
Project topic
Online Learning System
Document type
Technical Documentation
Prepared for
Final Project / Program Manager Review
Prepared by
Huseyn Akberov


1. Introduction
Bu sənəd “Online Learning System” final layihəsinin texniki təsvirini təqdim edir. Məqsəd layihə üzərində işləməyə başlamazdan əvvəl sistemin funksionallığını, istifadəçi rollarını, əsas modullarını, data strukturunu, API yanaşmasını, təhlükəsizlik tələblərini və test planını program manager üçün aydın şəkildə göstərməkdir.
Online Learning System tələbələrin onlayn kurslara yazılması, dərs materiallarını izləməsi, tapşırıqları göndərməsi və nəticələrini görməsi üçün hazırlanacaq web əsaslı platformadır. Müəllimlər kurs və dərs materiallarını idarə edəcək, admin isə sistem üzrə istifadəçi və kontent nəzarətini həyata keçirəcək.
2. Project Objectives
Tələbələr üçün kurs axtarışı, yazılma və öyrənmə prosesini mərkəzləşdirmək.
Müəllimlərə kurs, modul, dərs və tapşırıq idarəetməsi üçün rahat panel təqdim etmək.
Qiymətləndirmə, progress tracking və bildiriş mexanizmlərini sistem daxilində toplamaq.
Admin üçün istifadəçi, kurs və kateqoriya idarəetməsi yaratmaq.
Final layihə üçün real istifadə ssenarilərinə uyğun, genişləndirilə bilən MVP hazırlamaq.
3. Scope
3.1 In Scope
Authentication və authorization
Student, Teacher və Admin panelləri
Kurs kataloqu və kurs detalları
Dərs materiallarının modullar üzrə göstərilməsi
Tapşırıq göndərmə və müəllim feedback-i
Progress tracking və bildirişlər
Responsiv web interfeys
Admin dashboard statistics və reporting göstəriciləri
3.2 Out of Scope for MVP
Canlı video dərs sistemi
Online payment və subscription mexanizmi
Real-time chat və video conferencing
Mobile native app
AI-based course recommendation
4. Stakeholders and User Roles
Role
Main Responsibilities
Access Level
Student
Kursları axtarmaq, kursa yazılmaq, dərsləri izləmək, tapşırıq göndərmək, nəticələri görmək.
Own learning data
Teacher
Kurs yaratmaq, modullar və dərslər əlavə etmək, tapşırıq yaratmaq, tələbə cavablarını qiymətləndirmək.
Own courses and enrolled students
Admin
İstifadəçiləri, kursları, kateqoriyaları və sistem statistikalarını idarə etmək.
Full system management


5. Use Case Diagram
Aşağıdakı use case diagram sistemdəki əsas rolların hansı funksiyaları icra edəcəyini vizual göstərir.

Actor
Use Cases
Student
Register, Login, Browse Courses, Enroll Course, Watch Lesson, Submit Assignment, View Grades
Teacher
Create Course, Create Module, Upload Lesson, Create Assignment, Grade Submission
Admin
Manage Users, Manage Courses, View Reports


6. Functional Requirements
ID
Requirement
Description
FR-01
Qeydiyyat və giriş
Tələbə, müəllim və admin rolları üçün email/parol ilə hesab yaratma və sistemə giriş.
FR-02
Kurs kataloqu
İstifadəçi kursları kateqoriya, səviyyə, müəllim və açar sözə görə axtara və filtr edə bilməlidir.
FR-03
Kursa yazılma
Tələbə açıq kursa yazılır, şəxsi panelində kurs statusunu və dərs irəliləyişini görür.
FR-04
Dərs materialları
Müəllim video link, PDF, mətn materialı və əlavə resursları modullar üzrə yerləşdirir.
FR-05
Tapşırıqlar və quiz
Müəllim tapşırıq/quiz yaradır, tələbə cavab göndərir, sistem nəticəni saxlayır.
FR-06
Qiymətləndirmə
Müəllim tapşırıqları yoxlayır, bal və feedback əlavə edir; tələbə nəticəni panelində görür.
FR-07
Bildirişlər
Yeni dərs, deadline, qiymət və elanlar üçün sistemdaxili bildiriş göstərilir.
FR-08
Admin idarəetməsi
Admin istifadəçiləri, kursları, kateqoriyaları və sistem statistikalarını idarə edir.
FR-09
Dashboard statistics
Admin ümumi istifadəçi, tələbə, müəllim, kurs, enrollment və submission statistikalarını görə bilir.
FR-10
Profile management
İstifadəçi öz profil məlumatlarını görə və yeniləyə bilir.
FR-11
Certificate System
Kurs tamamlandıqda sistem avtomatik PDF sertifikat yaratmalı və tələbəyə yükləmə imkanı verməlidir.
FR-12
Quiz System
Müəllim quiz və suallar yarada bilməli, tələbə quiz-i tamamladıqdan sonra sistem cavabları avtomatik yoxlamalıdır.
FR-13
Course Search & Filter
İstifadəçi kursları açar söz, kateqoriya və səviyyəyə görə axtara və filtr edə bilməlidir.


7. Non-Functional Requirements
Category
Requirement
Performance
Əsas səhifələr normal internet bağlantısında 3 saniyədən az müddətdə yüklənməlidir.
Security
Parollar hash olunmalı, rol əsaslı icazələr backend səviyyəsində yoxlanmalıdır.
Usability
UI sadə, responsiv və mobil ekranda oxunaqlı olmalıdır.
Availability
Sistem MVP mərhələsində lokal/dev serverdə, final mərhələdə cloud hosting üzərində işləməlidir.
Maintainability
Kod modul strukturda yazılmalı, API və database dəyişiklikləri sənədləşdirilməlidir.
Caching
Redis cache course catalog, search/filter nəticələri və admin dashboard statistics üçün istifadə olunmalıdır. Cache invalidation kurs, enrollment və submission dəyişikliklərində nəzərə alınmalıdır.


8. System Architecture
Sistem client-server arxitekturası ilə qurulacaq. Frontend istifadəçi interfeysini təqdim edəcək, backend business logic və API-ləri idarə edəcək, database isə istifadəçi, kurs, tapşırıq və progress məlumatlarını saxlayacaq.
8.1 Final Technology Stack
Layer
Selected Technology
Purpose
Frontend
Next.js
Responsiv UI, routing, server/client components və portfolio üçün modern React stack
Backend
Python + FastAPI
REST API, async request handling, authentication, middleware və business logic
Database
PostgreSQL
Relational data model, join-lər və transaction-lar üçün uyğun database
ORM
SQLAlchemy + Alembic
Database models, query management və migration-ların idarə edilməsi
Authentication
JWT + bcrypt
Secure login, token based session və password hashing
Storage
Cloudinary
Lesson media, PDF/image upload və public URL management
Deployment
Vercel + Render/Railway
Next.js frontend və Python FastAPI backend-in final demo üçün cloud deployment-i
Cache
Redis
Course catalog, search/filter nəticələri, dashboard statistics və session-related temporary data üçün cache


8.2 High-Level Flow
İstifadəçi Next.js frontend üzərindən request göndərir.
Python FastAPI backend JWT token və rol icazəsini yoxlayır.
Backend SQLAlchemy ORM vasitəsilə PostgreSQL database ilə işləyir.
Tez-tez oxunan məlumatlar Redis cache-də saxlanılır; media faylları Cloudinary-yə yüklənir və URL database-də saxlanılır.
API JSON response qaytarır və frontend məlumatı uyğun dashboard-da göstərir.
9. Database Design and ER Diagram
Aşağıdakı ER diagram MVP üçün əsas entity-ləri və relation-ları göstərir. Layihə zamanı əlavə sahələr və relation-lar ehtiyaca görə genişləndirilə bilər.

Entity
Key Fields
Description
User
id, fullName, email, passwordHash, role, createdAt
Sistemdəki bütün istifadəçilər.
Course
id, title, description, categoryId, teacherId, level, status
Müəllimin yaratdığı kurs məlumatı.
Module
id, courseId, title, orderIndex
Kurs daxilində bölmə/modul.
Lesson
id, moduleId, title, contentType, contentUrl, duration
Modul daxilində dərs materialı.
Enrollment
id, userId, courseId, progress, enrolledAt
Tələbənin kursa yazılma məlumatı.
Assignment
id, courseId, title, description, deadline, maxScore
Kurs üzrə tapşırıq və son tarix.
Submission
id, assignmentId, studentId, answerUrl, score, feedback
Tələbənin göndərdiyi cavab və qiymət.
Notification
id, userId, type, message, isRead, createdAt
İstifadəçiyə göstərilən bildiriş.
Quiz
id, courseId, title, description, passingScore, timeLimit
Kurs daxilində avtomatik yoxlanan test/quiz məlumatı.
Question
id, quizId, questionText, options, correctAnswer, score
Quiz sualı, cavab variantları və düzgün cavab məlumatı.
QuizAttempt
id, quizId, studentId, score, submittedAt, passed
Tələbənin quiz cəhdi və avtomatik hesablanmış nəticəsi.
Certificate
id, studentId, courseId, certificateUrl, issuedAt
Kursu tamamlayan tələbə üçün yaradılan PDF sertifikat məlumatı.


10. API Design
API-lər REST prinsiplərinə uyğun planlaşdırılır. Bütün protected endpoint-lər JWT token və rol əsaslı authorization ilə qorunmalıdır.
Method
Endpoint
Purpose
POST
/api/auth/register
Yeni istifadəçi qeydiyyatı
POST
/api/auth/login
İstifadəçi girişi və token yaradılması
GET
/api/users/profile
Logged-in istifadəçinin profil məlumatını əldə etmək
PATCH
/api/users/profile
Logged-in istifadəçinin profil məlumatını yeniləmək
GET
/api/courses
Kurs siyahısı, axtarış və filter
POST
/api/courses
Müəllim/admin tərəfindən kurs yaratma
GET
/api/courses/:id
Kurs detalları və modullar
PATCH
/api/courses/:id
Kurs məlumatlarını yeniləmək
DELETE
/api/courses/:id
Kursu silmək və ya inactive etmək
POST
/api/courses/:id/enroll
Tələbənin kursa yazılması
POST
/api/modules
Kurs daxilində yeni modul yaratmaq
PATCH
/api/modules/:id
Modul məlumatını yeniləmək
POST
/api/lessons
Modul daxilində lesson/material yaratmaq
PATCH
/api/lessons/:id/complete
Tələbənin dərsi tamamladığını qeyd etmək
POST
/api/assignments
Yeni tapşırıq yaratmaq
POST
/api/assignments/:id/submit
Tapşırıq cavabının göndərilməsi
PATCH
/api/submissions/:id/grade
Müəllim tərəfindən qiymətləndirmə
GET
/api/notifications
İstifadəçi bildirişlərini əldə etmək
PATCH
/api/notifications/read
Bildirişləri oxunmuş kimi işarələmək
GET
/api/admin/stats
Admin dashboard statistikalarını əldə etmək
GET
/api/courses/search
Açar söz, category və level query parametrləri ilə kurs axtarışı
POST
/api/quizzes
Müəllim tərəfindən yeni quiz yaratmaq
POST
/api/quizzes/:id/questions
Quiz daxilində sual və cavab variantları əlavə etmək
GET
/api/quizzes/:id
Quiz suallarını tələbəyə göstərmək
POST
/api/quizzes/:id/submit
Quiz cavablarını göndərmək və avtomatik nəticə hesablamaq
GET
/api/courses/:id/certificate
Kurs tamamlandıqdan sonra tələbənin sertifikatını əldə etmək
POST
/api/certificates/generate
Kurs completion yoxlanıldıqdan sonra PDF sertifikat yaratmaq


11. User Interface Pages
Public pages: Home, Course Catalog, Course Detail, Login, Register.
Student dashboard: My Courses, Lesson View, Assignments, Grades, Notifications, Profile.
Teacher dashboard: My Courses, Course Builder, Modules/Lessons, Assignments, Submissions, Feedback.
Admin dashboard: Users, Courses, Categories, Reports/Statistics, Settings.
12. Dashboard Statistics
Admin panelində sistemin ümumi vəziyyətini göstərmək üçün aşağıdakı statistik kartlar yerləşdiriləcək.
Statistic
Description
Total Users
Sistemdə qeydiyyatdan keçmiş bütün istifadəçilərin sayı.
Total Students
Role dəyəri Student olan istifadəçilərin sayı.
Total Teachers
Role dəyəri Teacher olan istifadəçilərin sayı.
Total Courses
Sistemdə yaradılmış bütün kursların sayı.
Active Enrollments
Aktiv kurs yazılmalarının ümumi sayı.
Assignments Submitted
Tələbələr tərəfindən göndərilmiş tapşırıq cavablarının sayı.


13. Progress Tracking Formula
Tələbənin kurs üzrə progress göstəricisi tamamlanmış dərslərin ümumi dərs sayına nisbəti ilə hesablanacaq.
Formula
Explanation
Progress = (Completed Lessons / Total Lessons) * 100
Completed Lessons tələbənin tamamladığı dərslərdir. Total Lessons həmin kursdakı bütün dərslərin sayıdır. Nəticə faiz formatında göstərilir.
Example: (8 / 10) * 100 = 80%
Tələbə 10 dərsdən 8-ni tamamlayıbsa, kurs progress-i 80% olacaq.


14. Business Rules
Yalnız authenticated tələbə kursa yazıla bilər.
Tələbə yalnız yazıldığı kursun private materiallarını görə bilər.
Müəllim yalnız öz yaratdığı kursları redaktə edə bilər.
Admin bütün kurs və istifadəçilər üzərində nəzarət hüququna malikdir.
Deadline keçdikdən sonra tapşırıq “late submission” kimi işarələnə bilər.
Progress dərs tamamlandıqca və tapşırıq nəticələri daxil olduqca yenilənməlidir.
15. Security Requirements
Password hashing üçün bcrypt istifadə olunmalıdır.
JWT secret və database connection məlumatları .env faylında saxlanmalıdır.
Backend bütün rol icazələrini yenidən yoxlamalıdır; frontend yoxlaması təkbaşına kifayət deyil.
Input validation və basic sanitization bütün form request-lərində tətbiq edilməlidir.
Admin endpoint-ləri yalnız admin roluna açıq olmalıdır.
File upload varsa, fayl tipi və ölçüsü limitlənməlidir.
16. Testing Plan
Test Type
Examples
Unit testing
Validation helper-ləri, auth middleware, progress calculation logic.
Integration testing
Auth flow, course enrollment, assignment submission, grading flow.
UI testing
Login/register forms, dashboard navigation, course detail page, responsive layout.
Security testing
Unauthorized access, wrong role access, invalid token, password validation.
User acceptance testing
Student kursa yazılır, dərs izləyir, tapşırıq göndərir; müəllim qiymətləndirir.


17. Deployment Plan
Development environment local machine üzərində qurulacaq.
Code GitHub repository-də saxlanacaq və feature-based commit-lərlə idarə olunacaq.
Frontend Vercel üzərində deploy edilə bilər.
Backend Render/Railway üzərində Python FastAPI API kimi yerləşdirilə bilər.
Database üçün hosted PostgreSQL instance istifadə edilə bilər.
Cloudinary media storage üçün environment variables ilə qoşulacaq.
Final demo üçün test user hesabları əvvəlcədən hazırlanacaq.
18. Milestones
Phase
Deliverables
Phase 1 - Documentation Approval
Technical documentation hazırlanır və program manager təsdiqi alınır.
Phase 2 - Project Setup
Repository, Next.js frontend, Python FastAPI backend, PostgreSQL schema, SQLAlchemy/Alembic migrations, Redis cache və environment setup.
Phase 3 - Core Auth and Roles
Register/login, JWT, role-based dashboard routing.
Phase 4 - Course Management
Kurs yaratma, catalog, course detail, enrollment.
Phase 5 - Lessons and Assignments
Module/lesson management, submissions, grading, progress formula.
Phase 6 - Admin and Reporting
Dashboard statistics, user/course management, notification read state.
Phase 7 - Polish and Testing
Responsive UI, validation, testing, bug fixing, final deployment.
Phase 8 - Certificates, Quiz and Search
PDF certificate generation, automatic quiz checking, keyword/category/level search and filters.


19. Acceptance Criteria
Student hesab yaradıb sistemə daxil ola bilir.
Student kursları görür, kursa yazılır və dərs materiallarına daxil olur.
Teacher kurs, modul, dərs və tapşırıq yarada bilir.
Student tapşırıq göndərə bilir və teacher həmin tapşırığı qiymətləndirə bilir.
Admin istifadəçi və kurs məlumatlarını idarə edə bilir.
Admin dashboard-da Total Users, Total Students, Total Teachers, Total Courses, Active Enrollments və Assignments Submitted statistikalarını görə bilir.
Progress formula düzgün hesablanır və tələbə dashboard-da faiz kimi göstərilir.
Sistem desktop və mobile ölçülərdə stabil görünür.
Protected səhifələr icazəsiz istifadəçilərə açılmır.
20. Risks and Mitigation
Risk
Mitigation
Layihə scope-unun böyüməsi
MVP funksiyalar prioritetləşdirilir, payment/chat/live video sonrakı mərhələyə saxlanılır.
File/video storage çətinliyi
MVP-də Cloudinary linkləri və limitli file upload istifadə olunur.
Authorization bug-ları
Backend middleware və role-based test case-lər yazılır.
Vaxt məhdudiyyəti
Əvvəlcə auth, course catalog, enrollment, lesson və assignment flow tamamlanır.
Cache-in köhnə məlumat göstərməsi
Redis key-ləri üçün TTL təyin olunur və kurs/enrollment/submission dəyişikliklərində cache invalidation tətbiq edilir.


21. Additional Feature Modules
Bu bölmə sonradan əlavə edilən üç mühüm LMS funksiyasını izah edir: Certificate System, Quiz System və Course Search & Filter. Bu funksiyalar layihəni sadə kurs platformasından daha tam onlayn öyrənmə sisteminə çevirir.
21.1 Certificate System
Certificate System kurs tamamlandıqdan sonra tələbə üçün avtomatik PDF sertifikat yaratmaq üçün nəzərdə tutulur. Sertifikat tələbənin adı, kurs adı, müəllim adı, completion date və unikal certificate ID məlumatlarını daşımalıdır.
Sertifikat yalnız kurs progress-i 100% olduqda yaradılmalıdır.
PDF fayl backend-də generate olunmalı və Cloudinary və ya server storage üzərində saxlanmalıdır.
Certificate URL database-də Certificate entity-si daxilində saxlanmalıdır.
Tələbə sertifikatı Student Dashboard daxilindən görə və yükləyə bilməlidir.
Eyni kurs üçün eyni tələbəyə təkrar sertifikat yaradılmamalıdır; mövcud certificate record qaytarılmalıdır.
21.2 Quiz System
Quiz System müəllimlərə kurs daxilində testlər yaratmağa, tələbələrə isə həmin testləri həll edib nəticəni dərhal görməyə imkan verəcək. Cavablar backend tərəfindən avtomatik yoxlanacaq.
Müəllim quiz title, description, passing score və optional time limit təyin edə bilməlidir.
Hər quiz bir neçə question-dan ibarət ola bilər.
Question variantlı cavablar və bir correctAnswer saxlamalıdır.
Tələbə quiz-i submit etdikdə sistem düzgün cavabları hesablayıb score çıxarmalıdır.
QuizAttempt nəticəsi studentId, quizId, score, submittedAt və passed statusu ilə saxlanmalıdır.
21.3 Course Search & Filter
Course Search & Filter istifadəçiyə kursları daha sürətli tapmaq üçün açar söz, kateqoriya və səviyyə üzrə axtarış imkanı verəcək. Bu funksiya Public Course Catalog səhifəsində əsas filter paneli kimi göstəriləcək.
Keyword search kurs title və description sahələrində axtarış aparmalıdır.
Category filter seçilmiş kateqoriyaya aid kursları göstərməlidir.
Level filter Beginner, Intermediate və Advanced kimi səviyyələrə görə nəticəni daraltmalıdır.
Filter-lər birlikdə işləməlidir; məsələn keyword + category + level eyni request-də tətbiq edilə bilməlidir.
Backend endpoint query parametrləri qəbul etməlidir: /api/courses/search?keyword=react&category=programming&level=beginner.
21.4 Feature Acceptance Criteria
Feature
Acceptance Criteria
Certificate System
Kurs progress-i 100% olduqda PDF sertifikat yaranır, certificate URL saxlanılır və tələbə dashboard-da download imkanı görür.
Quiz System
Tələbə quiz cavablarını göndərir, sistem avtomatik score hesablayır və nəticəni QuizAttempt olaraq saxlayır.
Course Search & Filter
Course Catalog səhifəsində keyword, category və level filter-ləri birlikdə işləyir və uyğun kurs siyahısı qaytarılır.


22. Backend Language and Cache Update
Backend dili Python olaraq seçilir. API layer üçün FastAPI istifadə olunacaq, çünki Python ekosistemi ilə sürətli REST API yazmağa, avtomatik OpenAPI documentation yaratmağa və async request-ləri rahat idarə etməyə imkan verir.
22.1 Python Backend Stack
Component
Technology
Reason
Backend framework
FastAPI
Python əsaslı REST API, async support və avtomatik API docs.
Database ORM
SQLAlchemy
PostgreSQL modelləri və query-lərin Python ilə idarə olunması.
Migration tool
Alembic
Database schema dəyişikliklərinin version-controlled migration kimi saxlanması.
Auth
JWT + bcrypt/passlib
Token-based login və secure password hashing.
Cache
Redis
Tez-tez istifadə olunan məlumatların sürətli qaytarılması və database load-un azaldılması.


22.2 Redis Cache Strategy
Course catalog cache: popular course list və category/level filter nəticələri qısa TTL ilə Redis-də saxlanacaq.
Search cache: keyword + category + level query nəticələri cache key kimi saxlanacaq.
Dashboard statistics cache: Total Users, Total Courses, Active Enrollments kimi admin statistikaları qısa müddətli cache ediləcək.
Cache invalidation: course create/update/delete, enrollment və submission dəyişikliklərində uyğun Redis key-ləri silinəcək.
Fallback rule: Redis işləməsə, backend database-dən cavab qaytarmalıdır; cache sistemin əsas funksiyalarını bloklamamalıdır.

23. Conclusion
Bu technical documentation “Online Learning System” layihəsinin təsdiq mərhələsi üçün əsas planı təqdim edir. ER Diagram, Use Case Diagram, konkret technology stack, genişləndirilmiş API siyahısı, dashboard statistics və progress tracking formula əlavə edilmişdir. Sənəd təsdiqləndikdən sonra development mərhələsində database schema, API implementation, frontend pages və testing addım-addım icra olunacaq.

