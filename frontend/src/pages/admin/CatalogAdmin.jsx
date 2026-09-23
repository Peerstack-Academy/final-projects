import { useEffect, useState } from "react";

import ErrorMessage from "../../components/ErrorMessage";
import { catalogService } from "../../services/catalogService";

function ReferenceList({ title, items, onCreate, fields }) {
  const [form, setForm] = useState(Object.fromEntries(fields.map((f) => [f.name, f.default ?? ""])));
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      await onCreate(form);
      setForm(Object.fromEntries(fields.map((f) => [f.name, f.default ?? ""])));
    } catch (err) {
      setError(err);
    }
  };

  return (
    <section className="catalog-admin-section">
      <h2>{title}</h2>
      <ul className="simple-list">
        {items.map((item) => <li key={item.id}>{item.name}</li>)}
      </ul>
      <form className="inline-form" onSubmit={handleSubmit}>
        {fields.map((f) => (
          <input
            key={f.name}
            type={f.type || "text"}
            placeholder={f.label}
            value={form[f.name]}
            onChange={(e) => setForm({ ...form, [f.name]: e.target.value })}
          />
        ))}
        <button className="btn btn-primary btn-sm" type="submit">Add</button>
      </form>
      <ErrorMessage error={error} />
    </section>
  );
}

export default function CatalogAdmin() {
  const [genres, setGenres] = useState([]);
  const [formats, setFormats] = useState([]);
  const [ageRatings, setAgeRatings] = useState([]);

  const loadAll = () => {
    catalogService.listGenres().then((d) => setGenres(d.results || d));
    catalogService.listFormats().then((d) => setFormats(d.results || d));
    catalogService.listAgeRatings().then((d) => setAgeRatings(d.results || d));
  };

  useEffect(() => { loadAll(); }, []);

  return (
    <main className="page">
      <h1>Catalog Reference Data</h1>
      <ReferenceList
        title="Genres" items={genres} fields={[{ name: "name", label: "New genre name" }]}
        onCreate={async (data) => { await catalogService.createGenre(data); loadAll(); }}
      />
      <ReferenceList
        title="Formats" items={formats} fields={[{ name: "name", label: "New format name" }]}
        onCreate={async (data) => { await catalogService.createFormat(data); loadAll(); }}
      />
      <ReferenceList
        title="Age Ratings" items={ageRatings}
        fields={[{ name: "name", label: "Name" }, { name: "minimum_age", label: "Min age", type: "number", default: 0 }, { name: "sort_order", label: "Sort order", type: "number", default: 0 }]}
        onCreate={async (data) => { await catalogService.createAgeRating(data); loadAll(); }}
      />
    </main>
  );
}
