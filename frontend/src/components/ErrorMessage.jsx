export default function ErrorMessage({ error, fallback = "Something went wrong." }) {
  if (!error) return null;
  const message = error.response?.data?.message || error.message || fallback;
  return (
    <div className="error-message" role="alert">
      {message}
    </div>
  );
}
