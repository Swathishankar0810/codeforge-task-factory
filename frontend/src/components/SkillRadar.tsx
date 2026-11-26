import React, { useEffect, useState } from 'react';
import { SkillProfile } from '../types';
import { CodeForgeAPI } from '../services/api';

interface SkillRadarProps {
  onLaunchTask: (taskSlug: string) => void;
}

export const SkillRadar: React.FC<SkillRadarProps> = ({ onLaunchTask }) => {
  const [profile, setProfile] = useState<SkillProfile | null>(null);
  const [recommendation, setRecommendation] = useState<any>(null);

  useEffect(() => {
    CodeForgeAPI.getLearnerProfile().then(setProfile).catch(console.error);
    CodeForgeAPI.getAdaptiveRecommendation().then(setRecommendation).catch(console.error);
  }, []);

  if (!profile) {
    return <div className="text-gray-400 text-xs">Loading learner skill profile...</div>;
  }

  const matrix = profile.skill_matrix || {};

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
      {/* Skill Breakdown (5 cols) */}
      <div className="lg:col-span-5 bg-gray-900 border border-gray-800 rounded-2xl p-6 shadow-xl space-y-4">
        <h3 className="text-xs font-bold text-white uppercase tracking-wider">
          Multidimensional Skill Matrix
        </h3>
        <p className="text-[11px] text-gray-400">
          Learner skills evolve dynamically with each sandbox submission and test result.
        </p>

        <div className="space-y-3 pt-2">
          {Object.entries(matrix).map(([skill, val]) => (
            <div key={skill} className="space-y-1">
              <div className="flex justify-between text-xs text-gray-300">
                <span className="capitalize">{skill.replace('_', ' ')}</span>
                <span className="font-bold text-indigo-400">{val}%</span>
              </div>
              <div className="w-full bg-gray-950 h-2 rounded-full overflow-hidden border border-gray-800">
                <div
                  className="bg-gradient-to-r from-indigo-500 to-violet-500 h-full rounded-full transition-all duration-500"
                  style={{ width: `${val}%` }}
                />
              </div>
            </div>
          ))}
        </div>

        <div className="pt-4 border-t border-gray-800 flex justify-between text-xs text-gray-400">
          <span>Target Difficulty:</span>
          <span className="text-emerald-400 font-bold uppercase">{profile.recommended_difficulty}</span>
        </div>
      </div>

      {/* Adaptive Progression Card & Error Patterns (7 cols) */}
      <div className="lg:col-span-7 space-y-4">
        {/* Recommended Task */}
        {recommendation && (
          <div className="bg-gradient-to-r from-indigo-950/60 to-purple-950/60 border border-indigo-500/30 rounded-2xl p-6 shadow-xl">
            <span className="text-[10px] font-bold text-indigo-400 uppercase tracking-wider bg-indigo-500/10 px-2 py-0.5 rounded border border-indigo-500/20">
              Adaptive Recommendation
            </span>
            <h3 className="text-xl font-bold text-white mt-1">
              {recommendation.recommended_task?.title}
            </h3>
            <p className="text-xs text-indigo-200 mt-2 leading-relaxed">
              {recommendation.personalization_reason}
            </p>

            <div className="mt-4 flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap gap-1.5">
                {(recommendation.targeted_weaknesses || []).map((w: string, i: number) => (
                  <span key={i} className="px-2 py-0.5 text-[10px] rounded bg-gray-900 border border-gray-700 text-gray-300 font-mono">
                    {w}
                  </span>
                ))}
              </div>

              <button
                onClick={() => onLaunchTask(recommendation.recommended_task?.slug)}
                className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-xs shadow-md shadow-indigo-600/30 transition flex items-center gap-1.5"
              >
                Launch Task in Studio &rarr;
              </button>
            </div>
          </div>
        )}

        {/* Recurring Error Patterns */}
        <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 shadow-xl">
          <h3 className="text-xs font-bold text-white uppercase tracking-wider mb-3">
            Diagnostic Behavioral Error Patterns
          </h3>
          <div className="space-y-2">
            {(profile.recurring_error_patterns || []).map((pattern, idx) => (
              <div key={idx} className="p-3 rounded-lg bg-gray-950 border border-amber-500/20 text-xs flex items-center justify-between">
                <span className="text-amber-300 font-mono">⚠ {pattern.replace(/_/g, ' ')}</span>
                <span className="text-[10px] text-gray-500">Remedial Focus</span>
              </div>
            ))}
            {(!profile.recurring_error_patterns || profile.recurring_error_patterns.length === 0) && (
              <div className="text-xs text-gray-500">No recurring error patterns logged yet. Complete tasks to build your profile.</div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
