import { useEffect, useState } from "react";

import ErrorMessage from "../../components/ErrorMessage";
import LoadingSpinner from "../../components/LoadingSpinner";
import { useAuth } from "../../context/AuthContext";
import { customerService } from "../../services/customerService";

export default function Profile() {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    if (!user?.customer_profile_id) {
      setLoading(false);
      return;
    }
    customerService
      .get(user.customer_profile_id)
      .then(setProfile)
      .catch(setError)
      .finally(() => setLoading(false));
  }, [user]);

  const handleChange = (field) => (e) => setProfile({ ...profile, [field]: e.target.value });

  const handleSave = async (e) => {
    e.preventDefault();
    setError(null);
    setSaved(false);
    try {
      const updated = await customerService.update(profile.id, {
        first_name: profile.first_name,
        last_name: profile.last_name,
        phone_number: profile.phone_number,
        billing_address: profile.billing_address,
      });
      setProfile(updated);
      setSaved(true);
    } catch (err) {
      setError(err);
    }
  };

  if (loading) return <LoadingSpinner label="Loading profile..." />;
  if (!profile) return <ErrorMessage error={error} fallback="No profile found." />;

  return (
    <main className="page">
      <h1>My Profile</h1>
      <p className="muted">{profile.customer_number} · {user?.email}</p>
      <form className="detail-form" onSubmit={handleSave}>
        <label>First name<input value={profile.first_name} onChange={handleChange("first_name")} /></label>
        <label>Last name<input value={profile.last_name} onChange={handleChange("last_name")} /></label>
        <label>Phone<input value={profile.phone_number || ""} onChange={handleChange("phone_number")} /></label>
        <label>Billing address<input value={profile.billing_address || ""} onChange={handleChange("billing_address")} /></label>
        <ErrorMessage error={error} />
        {saved && <p className="success-message">Saved.</p>}
        <button className="btn btn-primary" type="submit">Save changes</button>
      </form>
    </main>
  );
}
