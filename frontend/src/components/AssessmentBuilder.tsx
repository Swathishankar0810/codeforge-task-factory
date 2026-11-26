import React, { useState } from 'react';
import { Task } from '../types';

interface AssessmentBuilderProps {
  tasks: Task[];
}

export const AssessmentBuilder: React.FC<AssessmentBuilderProps> = ({ tasks }) => {
  const [role, setRole] = useState('Junior Backend Engineer');
  const [title, setTitle] = useState('Backend Engineering Assessment 2026');
  const [duration, setDuration] = useState(45);
  const [selectedTaskIds, setSelectedTaskIds] = useState<string[]>(tasks.map(t => t.id));
  const [antiAI, setAntiAI] = useState(true);
  const [privateTests, setPrivateTests] = useState(true);
  const [isCreated, setIsCreated] = useState(false);

  const toggleTask = (id: string) => {
    setSelectedTaskIds(prev => 
      prev.includes(id) ? prev.filter(item => item !== id) : [...prev, id]
    );
  };

  const handleCreate = (e: React.FormEvent) => {
    e.preventDefault();
    setIsCreated(true);
  };

  return (
    <div className="space-y-6">
      <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 sm:p-8 shadow-xl">
        <div className="max-w-3xl">
          <span className="text-[10px] uppercase tracking-wider font-bold text-purple-400 bg-purple-500/10 px-2.5 py-1 rounded-md border border-purple-500/20">
            Recruiter &amp; Instructor Journey
          </span>
          <h2 className="text-2xl font-bold text-white mt-2">
            Assessment Builder &amp; Candidate Evaluation Suite
          </h2>
          <p className="text-xs text-gray-400 mt-1 leading-relaxed">
            Create role-specific technical assessments using verified CodeForge tasks. Configure anti-cheating parameters and receive automated evidence-based candidate diagnostic reports.
          </p>
        </div>

        <form onSubmit={handleCreate} className="mt-6 space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-semibold text-gray-300 uppercase tracking-wider mb-2">
                Assessment Title
              </label>
              <input
                type="text"
                value={title}
                onChange={e => setTitle(e.target.value)}
                className="w-full bg-gray-950 border border-gray-800 rounded-xl p-3 text-xs text-gray-100 focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-gray-300 uppercase tracking-wider mb-2">
                Target Role
              </label>
              <input
                type="text"
                value={role}
                onChange={e => setRole(e.target.value)}
                className="w-full bg-gray-950 border border-gray-800 rounded-xl p-3 text-xs text-gray-100 focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-gray-300 uppercase tracking-wider mb-2">
                Time Limit (Minutes)
              </label>
              <input
                type="number"
                value={duration}
                onChange={e => setDuration(Number(e.target.value))}
                className="w-full bg-gray-950 border border-gray-800 rounded-xl p-3 text-xs text-gray-100 focus:outline-none focus:border-indigo-500"
              />
            </div>
          </div>

          {/* Select Tasks */}
          <div>
            <label className="block text-xs font-semibold text-gray-300 uppercase tracking-wider mb-2">
              Select Verified Tasks to Include
            </label>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              {tasks.map(t => (
                <div
                  key={t.id}
                  onClick={() => toggleTask(t.id)}
                  className={`p-3 rounded-xl border cursor-pointer transition text-xs ${
                    selectedTaskIds.includes(t.id)
                      ? 'bg-indigo-950/40 border-indigo-500/60 text-white'
                      : 'bg-gray-950 border-gray-800 text-gray-400 hover:border-gray-700'
                  }`}
                >
                  <div className="flex justify-between items-center mb-1">
                    <span className="font-bold text-xs">{t.title}</span>
                    <span className="text-[10px] text-emerald-400 font-mono">{t.quality_score}/100</span>
                  </div>
                  <div className="text-[10px] text-gray-500 uppercase">{t.difficulty}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Anti-Cheating & Security Controls */}
          <div className="bg-gray-950 border border-gray-800 rounded-xl p-4 space-y-3">
            <h4 className="text-xs font-bold text-gray-200 uppercase tracking-wider">
              Anti-Cheating &amp; Anti-AI Protection
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs text-gray-300">
              <label className="flex items-center space-x-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={privateTests}
                  onChange={e => setPrivateTests(e.target.checked)}
                  className="rounded bg-gray-900 border-gray-700 text-indigo-600 focus:ring-0"
                />
                <span>Private Hidden Tests (Zero client-side leak)</span>
              </label>
              <label className="flex items-center space-x-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={antiAI}
                  onChange={e => setAntiAI(e.target.checked)}
                  className="rounded bg-gray-900 border-gray-700 text-indigo-600 focus:ring-0"
                />
                <span>Dynamic Variable Watermarking &amp; Behavioral Checks</span>
              </label>
            </div>
          </div>

          <div className="flex justify-end">
            <button
              type="submit"
              className="px-6 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-500 text-white font-semibold text-xs shadow-lg shadow-purple-600/30 transition"
            >
              Publish Assessment Package
            </button>
          </div>
        </form>

        {isCreated && (
          <div className="mt-6 p-4 bg-emerald-950/40 border border-emerald-500/30 rounded-xl text-xs space-y-2">
            <div className="text-emerald-400 font-bold">✓ Assessment Published Successfully!</div>
            <div className="text-gray-300">
              Candidate Invite Link: <span className="font-mono text-indigo-300 bg-gray-900 px-2 py-0.5 rounded">https://codeforge.io/assessment/asm_9281a8</span>
            </div>
            <div className="text-gray-400 text-[11px]">
              Includes {selectedTaskIds.length} tasks with automated evidence grading and bug-trap validation.
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
