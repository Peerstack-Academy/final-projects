import { useEffect, useState } from "react";

import ErrorMessage from "../../components/ErrorMessage";
import Table from "../../components/Table";
import { inventoryService } from "../../services/inventoryService";

const EMPTY_FORM = { name: "", code: "", address_line: "", city: "", country: "" };

export default function BranchesAdmin() {
  const [branches, setBranches] = useState([]);
  const [form, setForm] = useState(EMPTY_FORM);
  const [error, setError] = useState(null);

  const load = () => inventoryService.listBranches().then((d) => setBranches(d.results || []));

  useEffect(() => { load(); }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      await inventoryService.createBranch(form);
      setForm(EMPTY_FORM);
      load();
    } catch (err) {
      setError(err);
    }
  };

  return (
    <main className="page">
      <h1>Manage Branches</h1>
      <form className="detail-form" onSubmit={handleSubmit}>
        <label>Name<input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></label>
        <label>Code<input required value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} /></label>
        <label>Address<input required value={form.address_line} onChange={(e) => setForm({ ...form, address_line: e.target.value })} /></label>
        <label>City<input required value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} /></label>
        <label>Country<input required value={form.country} onChange={(e) => setForm({ ...form, country: e.target.value })} /></label>
        <ErrorMessage error={error} />
        <button className="btn btn-primary" type="submit">Create branch</button>
      </form>
      <Table
        columns={["Name", "Code", "City", "Country"]}
        rows={branches}
        renderRow={(b) => (
          <tr key={b.id}><td>{b.name}</td><td>{b.code}</td><td>{b.city}</td><td>{b.country}</td></tr>
        )}
      />
    </main>
  );
}
