import { useState, useEffect } from 'react';

export function useSchema() {
  const [schema, setSchema] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch('/api/schema')
      .then(res => {
        if (!res.ok) throw new Error('Failed to load schema');
        return res.json();
      })
      .then(data => {
        setSchema(data);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  return { schema, loading, error };
}
