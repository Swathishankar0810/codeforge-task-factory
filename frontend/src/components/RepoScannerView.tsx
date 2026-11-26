import React, { useState, useEffect } from 'react';
import { CodeForgeAPI } from '../services/api';

interface RepoOpportunity {
  file_path: string;
  target_symbol: string;
  opportunity_type: string;
  description: string;
  suggested_task_title: string;
  difficulty: string;
  estimated_minutes: number;
}

interface RepoScannerViewProps {
  onGenerateFromOpportunity: (title: string) => void;
}

export const RepoScannerView: React.FC<RepoScannerViewProps> = ({ onGenerateFromOpportunity }) => {
  const [repoData, setRepoData] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const scanRepo = async () => {
    setLoading(true);
    try {
      const data = await CodeForgeAPI.scanRepository('sample_repo', 'ecommerce-backend-core');
      setRepoData(data.analysis_summary || {});
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    scanRepo();
  }, []);

  return (
    <div className="space-y-6">
      <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 shadow-xl">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <span className="text-[10px] font-bold text-emerald-400 uppercase tracking-wider bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
              AST Repository Scanner
            </span>
            <h2 className="text-2xl font-bold text-white mt-1">Codebase Intelligence &amp; Opportunities</h2>
            <p className="text-xs text-gray-400">
              Scans target repository, builds module graph, calculates cyclomatic complexity, and spots anti-patterns.
            </p>
          </div>
          <button
            onClick={scanRepo}
            disabled={loading}
            className="px-4 py-2 rounded-lg bg-gray-800 hover:bg-gray-700 text-white text-xs font-semibold flex items-center gap-2 border border-gray-700 transition"
          >
            {loading ? 'Scanning AST...' : '↻ Rescan "sample_repo"'}
          </button>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6">
          <div className="bg-gray-950 border border-gray-800 rounded-xl p-4">
            <div className="text-xs text-gray-400">Files Scanned</div>
            <div className="text-2xl font-black text-white mt-1">{repoData?.total_files || 4}</div>
            <div className="text-[11px] text-emerald-400 mt-1">Python 3.12</div>
          </div>
          <div className="bg-gray-950 border border-gray-800 rounded-xl p-4">
            <div className="text-xs text-gray-400">Total Functions</div>
            <div className="text-2xl font-black text-white mt-1">{repoData?.total_functions || 13}</div>
            <div className="text-[11px] text-gray-500 mt-1">AST Parsed</div>
          </div>
          <div className="bg-gray-950 border border-gray-800 rounded-xl p-4">
            <div className="text-xs text-gray-400">Test Coverage</div>
            <div className="text-2xl font-black text-rose-400 mt-1">&lt; 30%</div>
            <div className="text-[11px] text-rose-400 mt-1">Critical Deficit</div>
          </div>
          <div className="bg-gray-950 border border-gray-800 rounded-xl p-4">
            <div className="text-xs text-gray-400">Detected Opportunities</div>
            <div className="text-2xl font-black text-indigo-400 mt-1">{repoData?.opportunities?.length || 3}</div>
            <div className="text-[11px] text-indigo-400 mt-1">Ready for Task Creation</div>
          </div>
        </div>

        {/* Opportunities List */}
        <div className="mt-8">
          <h3 className="text-xs font-bold text-gray-300 uppercase tracking-wider mb-3">
            High-Value Task Opportunities Extracted from AST
          </h3>
          <div className="border border-gray-800 rounded-xl overflow-hidden divide-y divide-gray-800">
            {(repoData?.opportunities || []).map((opp: RepoOpportunity, idx: number) => (
              <div key={idx} className="p-4 bg-gray-950 hover:bg-gray-900/60 transition flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                  <div className="flex items-center space-x-2">
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                      {opp.opportunity_type}
                    </span>
                    <span className="text-xs font-mono text-gray-400">
                      {opp.file_path} &rarr; <span className="text-gray-200">{opp.target_symbol}</span>
                    </span>
                  </div>
                  <div className="text-sm font-bold text-white mt-1">{opp.suggested_task_title}</div>
                  <div className="text-xs text-gray-400 mt-0.5">{opp.description}</div>
                </div>

                <button
                  onClick={() => onGenerateFromOpportunity(opp.suggested_task_title)}
                  className="px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-md shadow-indigo-600/30 whitespace-nowrap self-start md:self-auto"
                >
                  Generate Verified Task &rarr;
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
