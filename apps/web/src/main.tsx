import React from 'react';
import ReactDOM from 'react-dom/client';
import { createBrowserRouter, RouterProvider, Link } from 'react-router-dom';
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query';
import './index.css';
import { Button } from '@marketing-hub/ui';
import { Line, LineChart, ResponsiveContainer, XAxis, YAxis, Tooltip } from 'recharts';
import AAReportPage from './pages/AAReport';

const queryClient = new QueryClient();

const data = [
  { name: 'Mon', uv: 40 },
  { name: 'Tue', uv: 30 },
  { name: 'Wed', uv: 20 },
  { name: 'Thu', uv: 27 },
  { name: 'Fri', uv: 18 },
  { name: 'Sat', uv: 23 },
  { name: 'Sun', uv: 34 },
];

function Home() {
  const API_BASE = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';
  const { data, isLoading, isError } = useQuery({
    queryKey: ['health'],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/health`);
      if (!res.ok) throw new Error('Failed');
      return res.json();
    },
    // Fetch once on mount; no recurring refetches
    staleTime: Infinity,
    refetchOnWindowFocus: false,
    refetchOnReconnect: false,
    retry: false,
  });
  return (
    <div className="min-h-screen bg-neutral-300 text-neutral-0">
      <header className="p-6 bg-primary text-white">
        <div className="max-w-5xl mx-auto flex items-center justify-between">
          <h1 className="text-2xl font-semibold">Marketing Hub</h1>
          <nav className="space-x-4">
            <Link to="/" className="hover:underline">Home</Link>
            <Link to="/chart" className="hover:underline">Chart</Link>
            <Link to="/aa-report" className="hover:underline">AA Report</Link>
          </nav>
        </div>
      </header>
      <main className="max-w-5xl mx-auto p-6 space-y-6">
        <h2 className="text-xl text-neutral-700">Hello World</h2>
        <p className="text-neutral-700">A starter React + Vite + Tailwind + Query + Router + Recharts app.</p>
        <div className="space-x-3">
          <Button>Primary Button</Button>
          <Button variant="accent2">Accent 2</Button>
          <Button variant="accent3">Accent 3</Button>
        </div>
        <div className="mt-4 text-sm">
          <span className="font-semibold">API Health:</span>{' '}
          {isLoading && <span>checking…</span>}
          {isError && <span className="text-red-600">unreachable</span>}
          {data && <span className="text-green-700">{data.status}</span>}
        </div>
      </main>
    </div>
  );
}

function ChartPage() {
  return (
    <div className="min-h-screen bg-neutral-300 text-neutral-0">
      <header className="p-6 bg-link text-white">
        <div className="max-w-5xl mx-auto flex items-center justify-between">
          <h1 className="text-2xl font-semibold">Simple Chart</h1>
          <Link to="/" className="hover:underline">Back</Link>
        </div>
      </header>
      <main className="max-w-5xl mx-auto p-6">
        <div className="w-full h-80 bg-white rounded p-4">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={data}>
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="uv" stroke="#006DA8" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </main>
    </div>
  );
}

const router = createBrowserRouter([
  { path: '/', element: <Home /> },
  { path: '/chart', element: <ChartPage /> },
  { path: '/aa-report', element: <AAReportPage /> },
]);

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  </React.StrictMode>
);
