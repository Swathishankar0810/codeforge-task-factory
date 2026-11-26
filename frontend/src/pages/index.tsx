import React, { useState, useEffect } from 'react';
import Head from 'next/head';
import { Navbar } from '../components/Navbar';
import { TaskWizard } from '../components/TaskWizard';
import { RepoScannerView } from '../components/RepoScannerView';
import { CodeStudio } from '../components/CodeStudio';
import { PipelineVisualizer } from '../components/PipelineVisualizer';
import { SkillRadar } from '../components/SkillRadar';
import { AssessmentBuilder } from '../components/AssessmentBuilder';
import { AdminDashboard } from '../components/AdminDashboard';
import { GradingModal } from '../components/GradingModal';
import { Task, FeedbackReport } from '../types';
import { CodeForgeAPI } from '../services/api';

export default function Home() {
  const [activeTab, setActiveTab] = useState('wizard');
  const [tasks, setTasks] = useState<Task[]>([]);
  const [selectedTask, setSelectedTask] = useState<Task | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [feedback, setFeedback] = useState<FeedbackReport | null>(null);
  const [allPassed, setAllPassed] = useState(false);

  const loadTasks = async () => {
    try {
      const data = await CodeForgeAPI.getTasks();
      setTasks(data);
      if (data.length > 0 && !selectedTask) {
        const fullTask = await CodeForgeAPI.getTaskById(data[0].id);
        setSelectedTask(fullTask);
      }
    } catch (err) {
      console.error("Failed to load tasks", err);
    }
  };

  useEffect(() => {
    loadTasks();
  }, []);

  const handleSelectTask = async (task: Task) => {
    try {
      const fullTask = await CodeForgeAPI.getTaskById(task.id);
      setSelectedTask(fullTask);
      setActiveTab('studio');
    } catch (err) {
      console.error(err);
    }
  };

  const handleGenerate = async (payload: { source_type: string; prompt_or_goal: string; target_difficulty: string }) => {
    setIsGenerating(true);
    try {
      await CodeForgeAPI.generateTask(payload);
      await loadTasks();
    } catch (err) {
      alert("Task generation error: " + err);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleGraded = (report: FeedbackReport, passed: boolean) => {
    setFeedback(report);
    setAllPassed(passed);
  };

  return (
    <div className="min-h-screen bg-[#0b0f19] text-slate-100 flex flex-col font-sans antialiased">
      <Head>
        <title>CodeForge | AI Verification-First Task Factory</title>
        <meta name="description" content="Production-quality AI task factory generating verified software engineering tasks." />
      </Head>

      <Navbar activeTab={activeTab} setActiveTab={setActiveTab} />

      <main className="flex-1 max-w-7xl w-full mx-auto p-4 sm:p-6 lg:p-8">
        {activeTab === 'wizard' && (
          <TaskWizard
            tasks={tasks}
            onSelectTask={handleSelectTask}
            onGenerate={handleGenerate}
            isGenerating={isGenerating}
          />
        )}

        {activeTab === 'repo' && (
          <RepoScannerView
            onGenerateFromOpportunity={(title) => {
              handleGenerate({
                source_type: 'repo',
                prompt_or_goal: title,
                target_difficulty: 'junior'
              });
              setActiveTab('wizard');
            }}
          />
        )}

        {activeTab === 'studio' && (
          <CodeStudio
            task={selectedTask}
            onGraded={handleGraded}
          />
        )}

        {activeTab === 'pipeline' && (
          <PipelineVisualizer task={selectedTask} />
        )}

        {activeTab === 'profile' && (
          <SkillRadar
            onLaunchTask={(slug) => {
              const target = tasks.find(t => t.slug === slug);
              if (target) handleSelectTask(target);
            }}
          />
        )}

        {activeTab === 'assessments' && (
          <AssessmentBuilder tasks={tasks} />
        )}

        {activeTab === 'admin' && (
          <AdminDashboard />
        )}
      </main>

      <GradingModal
        feedback={feedback}
        allPassed={allPassed}
        onClose={() => setFeedback(null)}
        onGoToAdaptive={() => {
          setFeedback(null);
          setActiveTab('profile');
        }}
      />
    </div>
  );
}
