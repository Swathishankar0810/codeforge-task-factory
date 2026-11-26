import React from 'react';
import { FeedbackReport } from '../types';

interface GradingModalProps {
  feedback: FeedbackReport | null;
  allPassed: boolean;
  onClose: () => void;
  onGoToAdaptive: () => void;
}

export const GradingModal: React.FC<GradingModalProps> = ({
  feedback,
  allPassed,
  onClose,
  onGoToAdaptive
}) => {
  if (!feedback) return null;

  return (
    <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="bg-gray-900 border border-gray-800 rounded-2xl max-w-2xl w-full p-6 shadow-2xl space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-gray-800">
          <div className="flex items-center space-x-2">
            <span
              className={`px-2.5 py-0.5 rounded text-xs font-bold ${
                allPassed
                  ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                  : 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
              }`}
            >
              {allPassed ? '100% PASSED' : `FAILED (${feedback.overall_score}%)`}
            </span>
            <h3 className="text-base font-bold text-white">
              Automated Grading &amp; Diagnostic Report
            </h3>
          </div>
          <button onClick={onClose} className="text-gray-400 hover:text-white text-lg">
            ✕
          </button>
        </div>

        <div className="space-y-3 text-xs leading-relaxed">
          <div>
            <div className="text-gray-400 font-semibold mb-1">Correctness Diagnostic:</div>
            <div className="p-3 rounded-lg bg-gray-950 text-gray-200 border border-gray-800">
              {feedback.correctness_summary}
            </div>
          </div>

          <div>
            <div className="text-rose-400 font-semibold mb-1">Failed Edge Cases:</div>
            {feedback.edge_cases_failed && feedback.edge_cases_failed.length > 0 ? (
              <div className="space-y-1">
                {feedback.edge_cases_failed.map((fail, idx) => (
                  <div key={idx} className="text-rose-300 p-2 rounded bg-rose-950/30 border border-rose-900/30 font-mono text-[11px]">
                    ✗ {fail}
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-emerald-400 p-2 rounded bg-emerald-950/30 border border-emerald-900/30">
                ✓ All hidden boundary &amp; edge-case tests passed!
              </div>
            )}
          </div>

          <div>
            <div className="text-amber-400 font-semibold mb-1">Identified Conceptual Gaps:</div>
            <div className="p-3 rounded-lg bg-gray-950 text-amber-200/90 border border-gray-800">
              {feedback.conceptual_gaps && feedback.conceptual_gaps.length > 0
                ? feedback.conceptual_gaps.join(', ')
                : 'No conceptual gaps detected.'}
            </div>
          </div>

          <div>
            <div className="text-indigo-400 font-semibold mb-1">Adaptive Next Step:</div>
            <div className="p-3 rounded-lg bg-indigo-950/40 text-indigo-200 border border-indigo-500/20">
              {feedback.improvement_recommendation}
            </div>
          </div>
        </div>

        <div className="pt-3 border-t border-gray-800 flex justify-end space-x-2">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-lg bg-gray-800 hover:bg-gray-700 text-xs font-semibold text-gray-200"
          >
            Back to Code
          </button>
          <button
            onClick={onGoToAdaptive}
            className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white shadow-md shadow-indigo-600/30"
          >
            Next Recommended Task &rarr;
          </button>
        </div>
      </div>
    </div>
  );
};
