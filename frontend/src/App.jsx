import { useState } from 'react';
import { AnimatePresence } from 'framer-motion';
import Sidebar from './components/layout/Sidebar';
import Header from './components/layout/Header';
import Dashboard from './components/Dashboard';
import HealthQuery from './components/HealthQuery';
import MedicationTracker from './components/MedicationTracker';
import HealthMetrics from './components/HealthMetrics';
import HealthGoals from './components/HealthGoals';

export default function App() {
  const [activePage, setActivePage] = useState('dashboard');
  const [prefillQuery, setPrefillQuery] = useState('');

  const handleSampleQuery = (q) => {
    setPrefillQuery(q);
    setActivePage('query');
  };

  const renderPage = () => {
    switch (activePage) {
      case 'dashboard':
        return <Dashboard key="dashboard" onNavigate={setActivePage} />;
      case 'query':
        return (
          <HealthQuery
            key="query"
            prefillQuery={prefillQuery}
            onClearPrefill={() => setPrefillQuery('')}
          />
        );
      case 'medication':
        return <MedicationTracker key="medication" onNavigate={setActivePage} />;
      case 'metrics':
        return <HealthMetrics key="metrics" onNavigate={setActivePage} />;
      case 'goals':
        return <HealthGoals key="goals" onNavigate={setActivePage} />;
      default:
        return <Dashboard key="dashboard-default" onNavigate={setActivePage} />;
    }
  };

  return (
    <div className="min-h-screen bg-mesh relative overflow-hidden">
      {/* Animated Background Orbs */}
      <div className="orb orb-cyan" />
      <div className="orb orb-purple" />
      <div className="orb orb-green" />

      <Sidebar
        activePage={activePage}
        onPageChange={setActivePage}
        onSampleQuery={handleSampleQuery}
      />

      {/* Main Content */}
      <main
        className="relative z-10 transition-all duration-300 min-h-screen"
        style={{ marginLeft: 280, padding: '2rem 2.5rem' }}
      >
        <Header />
        <AnimatePresence mode="wait">
          {renderPage()}
        </AnimatePresence>

        {/* Footer */}
        <footer className="mt-16 py-6 border-t border-white/[0.03] text-center">
          <p className="text-[0.65rem] text-white/15">
            <span className="font-semibold text-white/25">Arogya AI</span> — AI-Powered Healthcare Monitoring Assistant
          </p>
          <p className="text-[0.55rem] text-white/10 mt-1">
            ⚕️ For educational purposes only. Not a substitute for professional medical advice.
          </p>
        </footer>
      </main>
    </div>
  );
}
