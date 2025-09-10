import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { Button } from '@marketing-hub/ui';

type AARequest = {
  rsid: string;
  globalFilters: Array<{ type: string; dateRange: string }>;
  metricContainer: { metrics: Array<{ id: string }> };
  dimension: string;
  settings: { limit: number; page: number };
};

type AAResponse = {
  totalPages: number;
  firstPage: boolean;
  lastPage: boolean;
  numberOfElements: number;
  columns: { dimension: { id: string; type: string }; columnIds: string[] };
  rows: Array<{ itemId: string; value: string; data: (number | string)[] }>;
  summaryData: { totals: (number | string)[] };
};

function formatDate(d: Date): string {
  return d.toISOString().slice(0, 10);
}

export default function AAReportPage() {
  const API_BASE = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';
  const [limit, setLimit] = React.useState(5);
  const [page, setPage] = React.useState(0);

  const end = new Date();
  const start = new Date();
  start.setDate(end.getDate() - 29);

  const req: AARequest = {
    rsid: 'dummy',
    globalFilters: [{ type: 'dateRange', dateRange: `${formatDate(start)}/${formatDate(end)}` }],
    metricContainer: { metrics: [{ id: 'metrics/visits' }, { id: 'metrics/click-through-rate' }] },
    dimension: 'variables/marketingchannel',
    settings: { limit, page },
  };

  const { data, isLoading, isError, refetch, isFetching } = useQuery<AAResponse>({
    queryKey: ['aa-report', limit, page, req.globalFilters[0].dateRange],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/aa/report`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(req),
      });
      if (!res.ok) throw new Error(`Request failed: ${res.status}`);
      return res.json();
    },
    keepPreviousData: true,
    refetchOnWindowFocus: false,
  });

  const nextPage = () => setPage((p) => p + 1);
  const prevPage = () => setPage((p) => Math.max(0, p - 1));

  React.useEffect(() => {
    // reset to first page when limit changes
    setPage(0);
  }, [limit]);

  return (
    <div className="min-h-screen bg-neutral-300 text-neutral-0">
      <header className="p-6 bg-primary text-white">
        <div className="max-w-5xl mx-auto flex items-center justify-between">
          <h1 className="text-2xl font-semibold">AA Mock Report</h1>
          <div className="text-sm opacity-90">Last 30 days • Marketing Channel</div>
        </div>
      </header>
      <main className="max-w-5xl mx-auto p-6 space-y-4">
        <div className="flex items-center gap-3">
          <label className="text-neutral-700 text-sm">Limit</label>
          <select
            value={limit}
            onChange={(e) => setLimit(parseInt(e.target.value, 10))}
            className="px-2 py-1 rounded border border-neutral-400 bg-white text-neutral-800"
          >
            {[5, 10, 20].map((n) => (
              <option key={n} value={n}>
                {n}
              </option>
            ))}
          </select>
          <Button onClick={() => refetch()} disabled={isFetching}>
            {isFetching ? 'Refreshing…' : 'Refresh'}
          </Button>
        </div>

        {isLoading && <div>Loading…</div>}
        {isError && <div className="text-red-700">Failed to load report.</div>}

        {data && (
          <div className="space-y-3">
            <div className="overflow-x-auto bg-white rounded">
              <table className="min-w-full text-sm">
                <thead>
                  <tr className="text-left bg-neutral-200">
                    <th className="px-3 py-2">{data.columns.dimension.id.replace('variables/', '')}</th>
                    {data.columns.columnIds.map((cid, idx) => (
                      <th key={cid} className="px-3 py-2">
                        {idx === 0 ? 'visits' : idx === 1 ? 'ctr' : `m${idx}`}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.rows.map((r) => (
                    <tr key={r.itemId} className="border-t border-neutral-200">
                      <td className="px-3 py-2">{r.value}</td>
                      {r.data.map((v, i) => (
                        <td key={i} className="px-3 py-2">
                          {typeof v === 'number' && i === 1 ? v.toFixed(3) : v as any}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr className="border-t border-neutral-300 font-semibold">
                    <td className="px-3 py-2">Totals</td>
                    {data.summaryData.totals.map((t, i) => (
                      <td key={i} className="px-3 py-2">
                        {typeof t === 'number' && i === 1 ? (t as number).toFixed(3) : t as any}
                      </td>
                    ))}
                  </tr>
                </tfoot>
              </table>
            </div>

            <div className="flex items-center justify-between">
              <div className="text-neutral-700 text-sm">
                Page {page + 1} of {data.totalPages} • {data.numberOfElements} items
              </div>
              <div className="flex gap-2">
                <Button onClick={prevPage} disabled={page === 0}>
                  Prev
                </Button>
                <Button onClick={nextPage} disabled={data.lastPage}>
                  Next
                </Button>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

