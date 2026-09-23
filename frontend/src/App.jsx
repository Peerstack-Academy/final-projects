import { BrowserRouter, Route, Routes } from "react-router-dom";

import { AuthProvider } from "./context/AuthContext";
import Layout from "./layouts/Layout";
import ProtectedRoute from "./routes/ProtectedRoute";

import Home from "./pages/Home";
import MovieDetail from "./pages/MovieDetail";
import Login from "./pages/Login";
import Register from "./pages/Register";

import CustomerDashboard from "./pages/customer/CustomerDashboard";
import Profile from "./pages/customer/Profile";
import Wishlist from "./pages/customer/Wishlist";
import Reservations from "./pages/customer/Reservations";
import Rentals from "./pages/customer/Rentals";
import RentalDetail from "./pages/customer/RentalDetail";

import StaffDashboard from "./pages/staff/StaffDashboard";
import ReturnsDesk from "./pages/staff/ReturnsDesk";
import StaffReservations from "./pages/staff/StaffReservations";
import OverdueRentals from "./pages/staff/OverdueRentals";

import AdminDashboard from "./pages/admin/AdminDashboard";
import MoviesAdmin from "./pages/admin/MoviesAdmin";
import CatalogAdmin from "./pages/admin/CatalogAdmin";
import BranchesAdmin from "./pages/admin/BranchesAdmin";
import PeopleAdmin from "./pages/admin/PeopleAdmin";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            {/* Public */}
            <Route path="/" element={<Home />} />
            <Route path="/movies/:id" element={<MovieDetail />} />
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />

            {/* Customer */}
            <Route path="/customer" element={<ProtectedRoute allowedRoles={["CUSTOMER"]}><CustomerDashboard /></ProtectedRoute>} />
            <Route path="/customer/profile" element={<ProtectedRoute allowedRoles={["CUSTOMER"]}><Profile /></ProtectedRoute>} />
            <Route path="/customer/wishlist" element={<ProtectedRoute allowedRoles={["CUSTOMER"]}><Wishlist /></ProtectedRoute>} />
            <Route path="/customer/reservations" element={<ProtectedRoute allowedRoles={["CUSTOMER"]}><Reservations /></ProtectedRoute>} />
            <Route path="/customer/rentals" element={<ProtectedRoute allowedRoles={["CUSTOMER"]}><Rentals /></ProtectedRoute>} />
            <Route path="/customer/rentals/:id" element={<ProtectedRoute allowedRoles={["CUSTOMER"]}><RentalDetail /></ProtectedRoute>} />

            {/* Staff */}
            <Route path="/staff" element={<ProtectedRoute allowedRoles={["STAFF"]}><StaffDashboard /></ProtectedRoute>} />
            <Route path="/staff/returns" element={<ProtectedRoute allowedRoles={["STAFF"]}><ReturnsDesk /></ProtectedRoute>} />
            <Route path="/staff/reservations" element={<ProtectedRoute allowedRoles={["STAFF"]}><StaffReservations /></ProtectedRoute>} />
            <Route path="/staff/overdue" element={<ProtectedRoute allowedRoles={["STAFF"]}><OverdueRentals /></ProtectedRoute>} />

            {/* Admin */}
            <Route path="/admin" element={<ProtectedRoute allowedRoles={["ADMIN"]}><AdminDashboard /></ProtectedRoute>} />
            <Route path="/admin/movies" element={<ProtectedRoute allowedRoles={["ADMIN"]}><MoviesAdmin /></ProtectedRoute>} />
            <Route path="/admin/catalog" element={<ProtectedRoute allowedRoles={["ADMIN"]}><CatalogAdmin /></ProtectedRoute>} />
            <Route path="/admin/branches" element={<ProtectedRoute allowedRoles={["ADMIN"]}><BranchesAdmin /></ProtectedRoute>} />
            <Route path="/admin/people" element={<ProtectedRoute allowedRoles={["ADMIN"]}><PeopleAdmin /></ProtectedRoute>} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
