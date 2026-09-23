import { useEffect, useState } from "react";

import ErrorMessage from "../../components/ErrorMessage";
import LoadingSpinner from "../../components/LoadingSpinner";
import StatusBadge from "../../components/StatusBadge";
import Table from "../../components/Table";
import { catalogService } from "../../services/catalogService";

const EMPTY_FORM = { title: "", description: "", release_year: new Date().getFullYear(), duration_minutes: 90, genre_id: "", age_rating_id: "", status: "DRAFT" };

export default function MoviesAdmin() {
  const [movies, setMovies] = useState([]);
  const [genres, setGenres] = useState([]);
  const [ageRatings, setAgeRatings] = useState([]);
  const [form, setForm] = useState(EMPTY_FORM);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const load = () =>
    Promise.all([catalogService.listMovies({ page_size: 100 }), catalogService.listGenres(), catalogService.listAgeRatings()])
      .then(([m, g, a]) => {
        setMovies(m.results || []);
        setGenres(g.results || g);
        setAgeRatings(a.results || a);
      })
      .catch(setError)
      .finally(() => setLoading(false));

  useEffect(() => { load(); }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      await catalogService.createMovie(form);
      setForm(EMPTY_FORM);
      load();
    } catch (err) {
      setError(err);
    }
  };

  if (loading) return <LoadingSpinner label="Loading movies..." />;

  return (
    <main className="page">
      <h1>Manage Movies</h1>
      <form className="detail-form" onSubmit={handleSubmit}>
        <h3>Add a movie</h3>
        <label>Title<input required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} /></label>
        <label>Description<textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} /></label>
        <label>Release year<input type="number" required value={form.release_year} onChange={(e) => setForm({ ...form, release_year: e.target.value })} /></label>
        <label>Duration (min)<input type="number" required value={form.duration_minutes} onChange={(e) => setForm({ ...form, duration_minutes: e.target.value })} /></label>
        <label>
          Genre
          <select required value={form.genre_id} onChange={(e) => setForm({ ...form, genre_id: e.target.value })}>
            <option value="">Select...</option>
            {genres.map((g) => <option key={g.id} value={g.id}>{g.name}</option>)}
          </select>
        </label>
        <label>
          Age rating
          <select required value={form.age_rating_id} onChange={(e) => setForm({ ...form, age_rating_id: e.target.value })}>
            <option value="">Select...</option>
            {ageRatings.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
          </select>
        </label>
        <label>
          Status
          <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
            <option value="DRAFT">Draft</option>
            <option value="PUBLISHED">Published</option>
          </select>
        </label>
        <ErrorMessage error={error} />
        <button className="btn btn-primary" type="submit">Create movie</button>
      </form>

      <Table
        columns={["Title", "Year", "Genre", "Status"]}
        rows={movies}
        renderRow={(m) => (
          <tr key={m.id}>
            <td>{m.title}</td>
            <td>{m.release_year}</td>
            <td>{m.genre}</td>
            <td><StatusBadge status={m.status} /></td>
          </tr>
        )}
      />
    </main>
  );
}
