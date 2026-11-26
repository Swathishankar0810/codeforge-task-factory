import React, { useState } from 'react';
import { Task, SubmissionResult, FeedbackReport } from '../types';
import { CodeForgeAPI } from '../services/api';

interface CodeStudioProps {
  task: Task | null;
  onGraded: (feedback: FeedbackReport, allPassed: boolean) => void;
}

export const CodeStudio: React.FC<CodeStudioProps> = ({ task, onGraded }) => {
  if (!task) {
    return (
      <div className="bg-gray-900 border border-gray-800 rounded-2xl p-12 text-center text-gray-400">
        <p className="text-sm">Please select a task from the Task Catalog or Repo Scanner to open the Coding Studio.</p>
      </div>
    );
  }

  const [activeLeftTab, setActiveLeftTab] = useState<'spec' | 'hints' | 'rubric' | 'solutions'>('spec');
  const [code, setCode] = useState(task.starter_code);
  const [isRunning, setIsRunning] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [testResults, setTestResults] = useState<SubmissionResult[]>([]);
  const [executionTime, setExecutionTime] = useState<number | null>(null);

  const handleReset = () => {
    setCode(task.starter_code);
  };

  const handleRunVisible = async () => {
    setIsRunning(true);
    try {
      const res = await CodeForgeAPI.submitSolution(task.id, code);
      setTestResults(res.results || []);
      setExecutionTime(res.execution_time_ms || 0);
    } catch (err: any) {
      alert("Execution error: " + err.message);
    } finally {
      setIsRunning(false);
    }
  };

  const handleSubmit = async () => {
    setIsSubmitting(true);
    try {
      const res = await CodeForgeAPI.submitSolution(task.id, code);
      setTestResults(res.results || []);
      setExecutionTime(res.execution_time_ms || 0);
      onGraded(res.feedback, res.all_passed);
    } catch (err: any) {
      alert("Submission error: " + err.message);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 h-[calc(100vh-140px)]">
      {/* Left Panel: Problem Statement & Hints (5 cols) */}
      <div className="lg:col-span-5 bg-gray-900 border border-gray-800 rounded-2xl flex flex-col overflow-hidden shadow-xl">
        <div className="p-4 border-b border-gray-800 flex items-center justify-between bg-gray-950/70">
          <div>
            <div className="flex items-center gap-1.5">
              <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                {task.difficulty.toUpperCase()}
              </span>
              <span className="text-[10px] uppercase font-mono font-bold px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                {(task.language || 'python').toUpperCase()}
              </span>
            </div>
            <h2 className="text-sm font-bold text-white mt-1 truncate max-w-sm">{task.title}</h2>
          </div>
          <div className="text-right">
            <span className="text-[11px] text-gray-400 block">Quality Score</span>
            <span className="text-xs font-black text-emerald-400">{task.quality_score} / 100</span>
          </div>
        </div>

        {/* Tab Switcher */}
        <div className="flex border-b border-gray-800 text-xs font-medium bg-gray-950/40">
          <button
            onClick={() => setActiveLeftTab('spec')}
            className={`px-4 py-2.5 transition ${activeLeftTab === 'spec' ? 'text-indigo-400 border-b-2 border-indigo-500 font-semibold' : 'text-gray-400 hover:text-white'}`}
          >
            Requirements
          </button>
          <button
            onClick={() => setActiveLeftTab('hints')}
            className={`px-4 py-2.5 transition ${activeLeftTab === 'hints' ? 'text-indigo-400 border-b-2 border-indigo-500 font-semibold' : 'text-gray-400 hover:text-white'}`}
          >
            Hints
          </button>
          <button
            onClick={() => setActiveLeftTab('rubric')}
            className={`px-4 py-2.5 transition ${activeLeftTab === 'rubric' ? 'text-indigo-400 border-b-2 border-indigo-500 font-semibold' : 'text-gray-400 hover:text-white'}`}
          >
            Rubric
          </button>
          <button
            onClick={() => setActiveLeftTab('solutions')}
            className={`px-4 py-2.5 transition ${activeLeftTab === 'solutions' ? 'text-indigo-400 border-b-2 border-indigo-500 font-semibold' : 'text-gray-400 hover:text-white'}`}
          >
            Ref Solutions
          </button>
        </div>

        {/* Tab Content */}
        <div className="flex-1 p-5 overflow-y-auto text-xs space-y-4 leading-relaxed text-gray-300">
          {activeLeftTab === 'spec' && (
            <div className="space-y-4">
              <div className="whitespace-pre-line leading-relaxed">{task.description}</div>
              <div>
                <h4 className="font-bold text-white text-xs mb-1">Learning Objectives:</h4>
                <ul className="list-disc list-inside space-y-1 text-gray-400">
                  {task.learning_objectives.map((obj, i) => <li key={i}>{obj}</li>)}
                </ul>
              </div>
            </div>
          )}

          {activeLeftTab === 'hints' && (
            <div className="space-y-3">
              <h4 className="font-bold text-white text-xs">Pedagogical Hints &amp; Edge Cases:</h4>
              {task.hints.map((hint, idx) => (
                <div key={idx} className="p-3 bg-gray-950 border border-gray-800 rounded-lg text-gray-300">
                  💡 {hint}
                </div>
              ))}
            </div>
          )}

          {activeLeftTab === 'rubric' && (
            <div className="space-y-2">
              <h4 className="font-bold text-white text-xs mb-2">Automated Evaluation Rubric:</h4>
              {Object.entries(task.evaluation_rubric || {}).map(([key, weight]) => (
                <div key={key} className="flex justify-between p-2.5 bg-gray-950 border border-gray-800 rounded-lg">
                  <span className="capitalize">{key.replace('_', ' ')}</span>
                  <span className="font-bold text-indigo-400">{weight} pts</span>
                </div>
              ))}
            </div>
          )}

          {activeLeftTab === 'solutions' && (
            <div className="space-y-4">
              <div className="text-[11px] text-gray-400">
                CodeForge generated dual reference solutions to verify consistent behavior:
              </div>
              {(task.solutions || []).map((sol, idx) => (
                <div key={idx} className="p-3 bg-gray-950 border border-gray-800 rounded-lg space-y-1">
                  <div className="font-bold text-indigo-300">{sol.variant_name}</div>
                  <div className="text-[10px] text-gray-400">{sol.approach_explanation}</div>
                  <div className="text-[10px] text-emerald-400">Complexity: {sol.time_complexity} time | {sol.space_complexity} space</div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Right Panel: Code Editor, Terminal, Test Results (7 cols) */}
      <div className="lg:col-span-7 flex flex-col space-y-4">
        {/* Editor Box */}
        <div className="flex-1 bg-gray-900 border border-gray-800 rounded-2xl flex flex-col overflow-hidden shadow-xl">
          <div className="px-4 py-2.5 border-b border-gray-800 bg-gray-950/80 flex items-center justify-between">
            <div className="flex items-center space-x-2 text-xs font-mono text-gray-400">
              <span className="text-indigo-400">📄</span>
              <span className="text-gray-200">solution.py</span>
              <span className="text-[10px] text-gray-500">(Isolated Sandbox)</span>
            </div>
            <div className="flex items-center space-x-2">
              <button
                onClick={handleReset}
                className="px-2.5 py-1 text-xs text-gray-400 hover:text-white rounded hover:bg-gray-800 transition"
              >
                Reset
              </button>
              <button
                onClick={handleRunVisible}
                disabled={isRunning}
                className="px-3.5 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700 text-indigo-300 font-semibold text-xs border border-gray-700 flex items-center gap-1.5 transition disabled:opacity-50"
              >
                {isRunning ? 'Running...' : '▶ Run Visible Tests'}
              </button>
              <button
                onClick={handleSubmit}
                disabled={isSubmitting}
                className="px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-xs shadow-md shadow-indigo-600/30 flex items-center gap-1.5 transition disabled:opacity-50"
              >
                {isSubmitting ? 'Grading...' : '🚀 Submit for Grading'}
              </button>
            </div>
          </div>

          <div className="flex-1 p-2 bg-[#0b0f19]">
            <textarea
              value={code}
              onChange={(e) => setCode(e.target.value)}
              className="w-full h-full bg-[#0b0f19] text-gray-100 font-mono text-xs p-3 focus:outline-none resize-none leading-relaxed"
              spellCheck={false}
            />
          </div>
        </div>

        {/* Terminal / Test Output */}
        <div className="h-44 bg-gray-950 border border-gray-800 rounded-2xl flex flex-col overflow-hidden">
          <div className="px-4 py-2 border-b border-gray-800 bg-gray-900/50 flex items-center justify-between text-xs">
            <div className="flex items-center space-x-2 font-mono text-gray-300">
              <span className="text-emerald-400">❯_</span>
              <span>Sandbox Test Runner &amp; Diagnostic Terminal</span>
            </div>
            {executionTime !== null && (
              <span className="text-[10px] text-gray-400">Duration: {executionTime} ms</span>
            )}
          </div>

          <div className="flex-1 p-3 font-mono text-xs overflow-y-auto text-gray-300 space-y-1">
            {testResults.length === 0 ? (
              <div className="text-gray-500">// Click 'Run Visible Tests' or 'Submit for Grading' to execute against sandbox suite.</div>
            ) : (
              testResults.map((r, i) => (
                <div key={i} className={r.passed ? 'text-emerald-400' : 'text-rose-400'}>
                  {r.passed ? '✓' : '✗'} {r.test_name} ({r.duration_ms} ms)
                  {r.error && <div className="pl-4 text-[10px] text-rose-300/80">{r.error}</div>}
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
