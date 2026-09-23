### 1. Bütünlüklə Yox Olan Modullar və Funksiyalar

1. **Endirim Kodları və Promosiyalar (Discount Codes & Promotional Campaigns)** *(Tələb 4.1)*
   - Verilənlər bazası modeli (`DiscountCode`, `Coupon` və s.), servisi, serializer-i və ya API endpoint-i **bütünlüklə yoxdur**.
2. **Çatdırılma Zonaları və Seçimləri (Shipping Zones & Delivery Options)** *(Tələb 4.1)*
   - Şəhər/Bölgə üzrə çatdırılma zonaları və qiymət tariflərini idarə edən model və ya API endpoint-ləri yoxdur. `Shipment` modelində yalnız düz mətn şəklində daxil edilən sadə `carrier` (daşıyıcı) sahəsi var.
3. **Mübahisələr və İddialar (Disputes)** *(Tələb 4.1)*
   - Admin üçün *Order, Refund requests və Disputes* idarə olunması tələb edildiyi halda, sistemdə **Dispute** (mübahisə/şikayət) modeli və ya idarəetmə mexanizmi yoxdur.
4. **Müştəri tərəfindən Qaytarma Sorğuları (Customer Refund Requests)** *(Tələb 4.1 & 4.3)*
   - Müştərinin təhvil aldığı sifariş üçün qaytarma/refund tələb edə biləcəyi heç bir endpoint və ya model yoxdur. Refund funksiyası yalnız admin tərəfindən birbaşa payment üzərindən çağırıla bilir.
5. **Avtomatik Aşağı-Stok Xəbərdarlıq Sistemi (Low-Stock Automated Alerts)** *(Tələb 4.1)*
   - Stok 5-dən aşağı düşdükdə bildiriş/xəbərdarlıq (email, event və ya webhook) göndərən avtomatik sistem yoxdur. Yalnız admin üçün passiv `GET /api/inventory/low-stock/` endpoint-i var.
6. **Satıcı Satış İcmalı və Gəlir Hesabatları (Seller Sales Summary & Revenue Reports)** *(Tələb 4.2)*
   - Satıcıların öz satış statistikalarını, ümumi gəlirlərini və hesabatlarını görə biləcəyi analitika endpoint-i və ya servisi **mövcud deyil**.
7. **Satıcının Məhsullarını Alan Müştərilərin Siyahısı (View Customers who Purchased Products)** *(Tələb 4.2)*
   - Satıcının öz məhsullarını satın almış müştərilərin siyahısını görməsi üçün heç bir API endpoint-i hazırlanmayıb.
8. **İstək Siyahısı (Wishlist)** *(Tələb 4.3)*
   - Müştərilərin məhsulları bəyənib Wishlist-ə əlavə etməsi üçün model, servis və ya API endpoint-ləri **bütünlüklə yoxdur**.
9. **Brendlər və Teqlər (Brands & Tags)** *(Tələb 9.1)*
   - API modul qruplarında `Organization: product categories, brands, and tags` tələb olunur, lakin layihədə `Brand` və `Tag` modelləri/endpoint-ləri yoxdur (yalnız `Category` var).

---

### 2. Kodda/Service-də Məntiqi Var Amma API Endpoint-inə Qoşulmayıb (Disconnected Logic)

1. **Alternativ Satıcı Təyini (Product Alternative Seller Assignment)** *(Tələb 7)*
   - Çoxsatıcılı (Multi-vendor) model üçün `ProductSellerAssignment` modeli və backend-də `ProductService.assign_seller(...)` koda yazılıb. **Lakin bu metodu çağıran heç bir API Endpoint / View yoxdur!** Nəticədə admin və ya başqa satıcı məhsula alternatif satıcı kimi özünü daxil edə bilmir.
2. **Kateqoriyanın Bərpası / Yenidən Aktivləşdirilməsi (Reactivate Category)** *(Tələb 4.1)*
   - Backend servisində `CategoryService.restore_category` funksiyası yazılıb, lakin `catalog/urls.py`-də kateqoriyanı bərpa etmək üçün **heç bir URL/Endpoint mapped olunmayıb**. Yalnız arxivləmə endpoint-i (`POST/DELETE /categories/<id>/archive/`) var.
3. **Məhsulun Arxivdən Çıxarılması / Aktivləşdirilməsi (Reactivate Product Listing)** *(Tələb 4.1)*
   - Məhsulu bərpa etmək üçün xüsusi service metodu və ya bərpa endpoint-i yoxdur (yalnız ümumi patch güncəlləməsi var).

---

### 3. Məntiqi Çatışmayan və ya Düzgün İşləməyən Məqamlar (Incomplete Business Logic)

1. **Satıcının Öz Məhsul Siyahılarını Görməsi (Seller Assigned Product Listings)** *(Tələb 4.2)*
   - Satıcının özünə təyin olunmuş `DRAFT`, `ACTIVE`, `ARCHIVED` statuslu məhsulları görməsi tələb olunur. Lakin `GET /api/catalog/products/` public endpoint-i **yalnız `status=ACTIVE`** olan məhsulları qaytarır. Satıcının öz qaralamalarını (`DRAFT`) və ya arxivlərini görməsi üçün xüsusi `SellerMyProductsView` endpoint-i hazırlanmayıb.
2. **Kateqoriya Status Sahəsi (Category Status Field)** *(Tələb 4.1)*
   - Tələbdə kateqoriyaların `DRAFT`, `ACTIVE`, `ARCHIVED` kimi statuslar idarə olunması qeyd olunsa da, `Category` modelində `status` sahəsi yoxdur, yalnız soft-delete üçün `is_deleted` istifadə olunur.

---

### 5. Frontend (React + Vite) Çatışmazlıqları

Frontend hazırda yalnız çox bazis müştəri interfeyslərinə (`Login`, `Register`, `Products`, `Cart`, `Orders`) malikdir. Aşağıdakı nəhəng bölmələr **Frontend-də tamamilə yoxdur**:

1. **Admin İdarəetmə Paneli (Admin Dashboard)**:
   - Kateqoriya yaratmaq/arxivləmək,
   - İstifadəçi hesablarını aktivləşdirmək/deaktiv etmək (`account_status`),
   - Aşağı stok xəbərdarlıqlarını görmək,
   - Sifariş statuslarını idarə etmək və refund etmək üçün **heç bir UI səhifəsi yoxdur**.
2. **Satıcı Paneli (Seller Dashboard)**:
   - Satıcının öz məhsul siyahılarını idarə etməsi,
   - Satıcıya gələn sifariş növbəsini (`Order queue`) görməsi,
   - Çatdırılma qeydi (`Shipment`) yaratması və izləməsi üçün **heç bir UI səhifəsi yoxdur**.
3. **Müştəri İnterfeysi Çatışmazlıqları**:
   - Məhsul təfərrüatları (Product Detail) səhifəsi,
   - Rəy və Qiymətləndirmə daxil etmə (Submit Reviews) interfeysi,
   - Sifarişlərin fiziki çatdırılmasını izləmə (Delivery tracking) interfeysi,
   - Wishlist interfeysi.

---

### 6. Testlərin Olmaması (Automated Tests Missing)

- Backend və ya Frontend layihəsində heç bir Unit Test və ya Integration Test faylı yer almır.