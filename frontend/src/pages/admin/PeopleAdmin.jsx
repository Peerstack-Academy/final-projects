import { useEffect, useState } from "react";

import ErrorMessage from "../../components/ErrorMessage";
import { customerService } from "../../services/customerService";
import { staffService } from "../../services/staffService";
import { inventoryService } from "../../services/inventoryService";

const EMPTY_CUSTOMER = { email: "", password: "", first_name: "", last_name: "", date_of_birth: "" };
const EMPTY_STAFF = { email: "", password: "", first_name: "", last_name: "", date_of_birth: "", branch: "" };

export default function PeopleAdmin() {
  const [branches, setBranches] = useState([]);
  const [customerForm, setCustomerForm] = useState(EMPTY_CUSTOMER);
  const [staffForm, setStaffForm] = useState(EMPTY_STAFF);
  const [customerError, setCustomerError] = useState(null);
  const [staffError, setStaffError] = useState(null);
  const [message, setMessage] = useState(null);

  useEffect(() => {
    inventoryService.listBranches().then((d) => setBranches(d.results || []));
  }, []);

  const handleCreateCustomer = async (e) => {
    e.preventDefault();
    setCustomerError(null);
    try {
      const created = await customerService.create(customerForm);
      setMessage(`Customer ${created.customer_number} created.`);
      setCustomerForm(EMPTY_CUSTOMER);
    } catch (err) {
      setCustomerError(err);
    }
  };

  const handleCreateStaff = async (e) => {
    e.preventDefault();
    setStaffError(null);
    try {
      const created = await staffService.create(staffForm);
      setMessage(`Staff member ${created.staff_number} created.`);
      setStaffForm(EMPTY_STAFF);
    } catch (err) {
      setStaffError(err);
    }
  };

  return (
    <main className="page">
      <h1>Create Accounts</h1>
      {message && <p className="success-message">{message}</p>}

      <div className="two-column">
        <form className="detail-form" onSubmit={handleCreateCustomer}>
          <h3>New Customer</h3>
          <label>Email<input type="email" required value={customerForm.email} onChange={(e) => setCustomerForm({ ...customerForm, email: e.target.value })} /></label>
          <label>Password<input type="password" required value={customerForm.password} onChange={(e) => setCustomerForm({ ...customerForm, password: e.target.value })} /></label>
          <label>First name<input required value={customerForm.first_name} onChange={(e) => setCustomerForm({ ...customerForm, first_name: e.target.value })} /></label>
          <label>Last name<input required value={customerForm.last_name} onChange={(e) => setCustomerForm({ ...customerForm, last_name: e.target.value })} /></label>
          <label>Date of birth<input type="date" required value={customerForm.date_of_birth} onChange={(e) => setCustomerForm({ ...customerForm, date_of_birth: e.target.value })} /></label>
          <ErrorMessage error={customerError} />
          <button className="btn btn-primary" type="submit">Create customer</button>
        </form>

        <form className="detail-form" onSubmit={handleCreateStaff}>
          <h3>New Staff Member</h3>
          <label>Email<input type="email" required value={staffForm.email} onChange={(e) => setStaffForm({ ...staffForm, email: e.target.value })} /></label>
          <label>Password<input type="password" required value={staffForm.password} onChange={(e) => setStaffForm({ ...staffForm, password: e.target.value })} /></label>
          <label>First name<input required value={staffForm.first_name} onChange={(e) => setStaffForm({ ...staffForm, first_name: e.target.value })} /></label>
          <label>Last name<input required value={staffForm.last_name} onChange={(e) => setStaffForm({ ...staffForm, last_name: e.target.value })} /></label>
          <label>Date of birth<input type="date" required value={staffForm.date_of_birth} onChange={(e) => setStaffForm({ ...staffForm, date_of_birth: e.target.value })} /></label>
          <label>
            Branch
            <select required value={staffForm.branch} onChange={(e) => setStaffForm({ ...staffForm, branch: e.target.value })}>
              <option value="">Select...</option>
              {branches.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
            </select>
          </label>
          <ErrorMessage error={staffError} />
          <button className="btn btn-primary" type="submit">Create staff</button>
        </form>
      </div>
    </main>
  );
}
