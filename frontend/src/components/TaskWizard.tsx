import React, { useState } from 'react';
import { Task } from '../types';

interface TaskWizardProps {
  tasks: Task[];
  onSelectTask: (task: Task) => void;
  onGenerate: (payload: { source_type: string; prompt_or_goal: string; target_difficulty: string }) => Promise<void>;
  isGenerating: boolean;
}

export const TaskWizard: React.FC<TaskWizardProps> = ({
  tasks,
  onSelectTask,
  onGenerate,
  isGenerating
}) => {
  const [sourceType, setSourceType] = useState<'repo' | 'goal' | 'job_desc' | 'syllabus'>('repo');
  const [prompt, setPrompt] = useState('Create three personalized tasks for a junior backend developer based on ecommerce-backend-core');
  const [difficulty, setDifficulty] = useState('junior');
  const [language, setLanguage] = useState('python');

  const sources = [
    { id: 'repo', title: 'GitHub Repo / ZIP', desc: 'Scan real bugs & TODOs', icon: '📦' },
    { id: 'goal', title: 'Learning Goal', desc: 'E.g. "Python recursion"', icon: '🎯' },
    { id: 'job_desc', title: 'Job Description', desc: 'Role-tailored tasks', icon: '💼' },
    { id: 'syllabus', title: 'Course Syllabus', desc: 'Curriculum-aligned', icon: '📚' },
  ];

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onGenerate({
      source_type: sourceType,
      prompt_or_goal: prompt,
      target_difficulty: difficulty,
      language: language
    } as any);
  };

  return (
    <div className="space-y-8">
      {/* Blueprint Generation Card */}
      <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 sm:p-8 shadow-xl">
        <div className="max-w-3xl">
          <span className="text-[10px] uppercase tracking-wider font-bold text-indigo-400 bg-indigo-500/10 px-2.5 py-1 rounded-md border border-indigo-500/20">
            Task Blueprint Generator
          </span>
          <h1 className="text-3xl font-extrabold text-white mt-3">
            Synthesize Verified Engineering Tasks
          </h1>
          <p className="text-gray-400 mt-2 text-xs sm:text-sm leading-relaxed">
            Unlike LeetCode’s fixed problem bank, CodeForge converts real repositories, syllabi, or job specs into executable tasks. Every task is validated with dual reference solutions and mutation bug traps before publishing.
          </p>
        </div>

        {/* Source Type Selector */}
        <div className="mt-8 grid grid-cols-2 md:grid-cols-4 gap-4">
          {sources.map((s) => (
            <button
              key={s.id}
              type="button"
              onClick={() => setSourceType(s.id as any)}
              className={`p-4 rounded-xl border text-left transition ${
                sourceType === s.id
                  ? 'border-indigo-500/60 bg-indigo-500/10 shadow-lg shadow-indigo-500/10'
                  : 'border-gray-800 bg-gray-950 hover:border-gray-700'
              }`}
            >
              <div className="text-2xl mb-2">{s.icon}</div>
              <div className="font-semibold text-white text-xs">{s.title}</div>
              <div className="text-[11px] text-gray-400 mt-0.5">{s.desc}</div>
            </button>
          ))}
        </div>

        {/* Input Form */}
        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label className="block text-xs font-semibold text-gray-300 uppercase tracking-wider mb-2">
              Requirement / Goal Description
            </label>
            <textarea
              rows={3}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              className="w-full bg-gray-950 border border-gray-800 rounded-xl p-3 text-xs sm:text-sm text-gray-100 focus:outline-none focus:border-indigo-500 transition leading-relaxed"
              placeholder="E.g. Ingest payment repository, identify edge cases, generate 3 backend tasks..."
            />
          </div>

          <div className="flex flex-wrap items-center justify-between gap-4 pt-2">
            <div className="flex items-center space-x-4">
              <div>
                <label className="text-[11px] text-gray-400 block mb-1">Target Difficulty</label>
                <select
                  value={difficulty}
                  onChange={(e) => setDifficulty(e.target.value)}
                  className="bg-gray-950 border border-gray-800 rounded-lg text-xs px-3 py-2 text-gray-200 focus:outline-none"
                >
                  <option value="junior">Junior Developer</option>
                  <option value="mid-level">Mid-Level Engineer</option>
                  <option value="senior">Senior Architect</option>
                </select>
              </div>

              <div>
                <label className="text-[11px] text-gray-400 block mb-1">Language</label>
                <select
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                  className="bg-gray-950 border border-gray-800 rounded-lg text-xs px-3 py-2 text-gray-200 focus:outline-none"
                >
                  <option value="python">Python 3.12+</option>
                  <option value="javascript">JavaScript / TypeScript</option>
                  <option value="sql">SQL (Relational)</option>
                  <option value="java">Java 17/21</option>
                  <option value="cpp">C++17/20</option>
                </select>
              </div>
            </div>

            <button
              type="submit"
              disabled={isGenerating}
              className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 text-white font-semibold text-xs sm:text-sm shadow-lg shadow-indigo-600/30 flex items-center gap-2 transition disabled:opacity-50"
            >
              {isGenerating ? (
                <>
                  <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></span>
                  Validating in Sandbox...
                </>
              ) : (
                <>
                  <span>⚡</span> Run Verification-First Factory
                </>
              )}
            </button>
          </div>
        </form>
      </div>

      {/* Published Tasks Grid */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <span className="text-emerald-400">✓</span> Verified Task Catalog
          </h2>
          <span className="text-xs text-gray-400">{tasks.length} Tasks Published</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {tasks.map((task) => (
            <div
              key={task.id}
              onClick={() => onSelectTask(task)}
              className="bg-gray-900 border border-gray-800 hover:border-indigo-500/50 rounded-xl p-5 cursor-pointer transition shadow-lg group flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between text-xs mb-2">
                  <div className="flex items-center gap-1.5">
                    <span className="uppercase font-bold tracking-wider text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20 text-[10px]">
                      {task.difficulty}
                    </span>
                    <span className="uppercase font-mono font-bold text-indigo-400 bg-indigo-500/10 px-2 py-0.5 rounded border border-indigo-500/20 text-[10px]">
                      {task.language}
                    </span>
                  </div>
                  <span className="text-xs font-mono text-gray-400">
                    Quality: <strong className="text-emerald-400">{task.quality_score}/100</strong>
                  </span>
                </div>
                <h3 className="font-bold text-white text-sm group-hover:text-indigo-400 transition">
                  {task.title}
                </h3>
                <p className="text-xs text-gray-400 mt-2 line-clamp-2">
                  {task.learning_objectives.join(', ')}
                </p>
              </div>

              <div className="mt-4 pt-3 border-t border-gray-800 flex items-center justify-between text-xs text-gray-500">
                <span className="text-emerald-400 font-medium">Dual Solved &amp; Mutated</span>
                <span className="text-indigo-400 group-hover:translate-x-1 transition font-medium flex items-center gap-1">
                  Open IDE &rarr;
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
