import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Bot, User, Loader2, Sparkles, AlertTriangle, CheckCircle2, Brain, Stethoscope } from 'lucide-react';
import { executeWorkflow } from '../lib/api';

const AGENT_STEPS = [
  { id: 1, label: 'Health Assessment Agent', icon: Brain, color: '#00d2ff' },
  { id: 2, label: 'Gathering Health Information', icon: Stethoscope, color: '#7c3aed' },
  { id: 3, label: 'Health Monitoring Agent', icon: Bot, color: '#10b981' },
  { id: 4, label: 'Report Complete', icon: CheckCircle2, color: '#10b981' },
];

function formatReport(text) {
  if (!text) return '';
  return text
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/^### (.+)$/gm, '<h3>$1</h3>')
    .replace(/^## (.+)$/gm, '<h2>$1</h2>')
    .replace(/^# (.+)$/gm, '<h1>$1</h1>')
    .replace(/^- (.+)$/gm, '<li>$1</li>')
    .replace(/^(\d+)\. (.+)$/gm, '<li>$2</li>')
    .replace(/(<li>.*<\/li>\n?)+/g, (m) => `<ul>${m}</ul>`)
    .replace(/---/g, '<hr/>')
    .replace(/\n\n/g, '</p><p>')
    .replace(/\n/g, '<br/>')
    .replace(/^/, '<p>')
    .replace(/$/, '</p>');
}

export default function HealthQuery({ prefillQuery, onClearPrefill }) {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  const [error, setError] = useState(null);
  const [currentStep, setCurrentStep] = useState(0);
  const responseRef = useRef(null);

  useEffect(() => {
    if (prefillQuery) {
      setQuery(prefillQuery);
      onClearPrefill?.();
    }
  }, [prefillQuery, onClearPrefill]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!query.trim() || loading) return;

    setLoading(true);
    setResponse(null);
    setError(null);
    setCurrentStep(1);

    const stepTimer1 = setTimeout(() => setCurrentStep(2), 3000);
    const stepTimer2 = setTimeout(() => setCurrentStep(3), 8000);

    try {
      const result = await executeWorkflow(query.trim());
      setResponse(result.response);
      setCurrentStep(4);
    } catch (err) {
      setError(err.message || 'Failed to process query');
      setCurrentStep(0);
    } finally {
      clearTimeout(stepTimer1);
      clearTimeout(stepTimer2);
      setLoading(false);
    }
  };

  useEffect(() => {
    if (response && responseRef.current) {
      responseRef.current.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }, [response]);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.4 }}
      className="max-w-4xl mx-auto space-y-6"
    >
      {/* Title */}
      <div className="text-center mb-8">
        <h2 className="text-2xl font-bold gradient-text mb-2">AI Health Assistant</h2>
        <p className="text-sm text-white/30">Powered by multi-agent RAG pipeline · Arogya AI</p>
      </div>

      {/* Query Form */}
      <form onSubmit={handleSubmit} className="relative">
        <div className="glass-card p-1.5 glow-cyan">
          <div className="flex items-center gap-2">
            <div className="flex-1 relative">
              <Sparkles className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-white/15" />
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Describe your health concern or ask a question..."
                className="w-full bg-transparent border-none outline-none text-sm text-white/90 placeholder:text-white/20
                           py-3.5 pl-11 pr-4"
                disabled={loading}
              />
            </div>
            <button
              type="submit"
              disabled={loading || !query.trim()}
              className="btn-primary px-5 py-2.5 rounded-xl"
            >
              {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
              <span className="hidden sm:inline">{loading ? 'Analyzing' : 'Analyze'}</span>
            </button>
          </div>
        </div>
      </form>

      {/* Agent Pipeline */}
      <AnimatePresence>
        {(loading || currentStep === 4) && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="glass-card p-5"
          >
            <p className="text-[0.65rem] font-semibold text-white/20 uppercase tracking-wider mb-3">
              Agent Pipeline
            </p>
            <div className="space-y-0">
              {AGENT_STEPS.map((step) => {
                const Icon = step.icon;
                const isActive = currentStep === step.id;
                const isDone = currentStep > step.id;
                const isPending = currentStep < step.id;

                return (
                  <div key={step.id} className="agent-step py-1.5">
                    <div
                      className="agent-step-dot"
                      style={{
                        background: isDone ? `${step.color}20` : isActive ? `${step.color}15` : 'rgba(255,255,255,0.04)',
                        border: `1.5px solid ${isDone || isActive ? step.color : 'rgba(255,255,255,0.08)'}`,
                      }}
                    >
                      <Icon className="w-2.5 h-2.5" style={{ color: isDone || isActive ? step.color : 'rgba(255,255,255,0.15)' }} />
                    </div>
                    <div className="flex items-center gap-2">
                      <span className={`text-xs font-medium ${isDone ? 'text-white/60' : isActive ? 'text-white/80' : 'text-white/20'}`}>
                        {step.label}
                      </span>
                      {isActive && loading && (
                        <Loader2 className="w-3 h-3 animate-spin" style={{ color: step.color }} />
                      )}
                      {isDone && <CheckCircle2 className="w-3 h-3 text-emerald-400" />}
                    </div>
                  </div>
                );
              })}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Error */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="glass-card p-4 border-red-500/20 flex items-start gap-3"
          >
            <AlertTriangle className="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" />
            <div>
              <p className="text-sm font-medium text-red-400">Error</p>
              <p className="text-xs text-white/40 mt-0.5">{error}</p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Response */}
      <AnimatePresence>
        {response && (
          <motion.div
            ref={responseRef}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="glass-card p-6 glow-green"
          >
            <div className="flex items-center gap-2 mb-4 pb-3 border-b border-white/[0.04]">
              <div className="w-7 h-7 rounded-lg bg-emerald-500/10 flex items-center justify-center">
                <Bot className="w-4 h-4 text-emerald-400" />
              </div>
              <div>
                <p className="text-xs font-semibold text-white/70">Arogya AI Report</p>
                <p className="text-[0.6rem] text-white/25">Multi-agent health assessment</p>
              </div>
              <span className="badge badge-success ml-auto">Complete</span>
            </div>
            <div
              className="report-content text-sm leading-relaxed"
              dangerouslySetInnerHTML={{ __html: formatReport(response) }}
            />
            <div className="mt-5 pt-3 border-t border-white/[0.04]">
              <p className="text-[0.6rem] text-white/15 flex items-center gap-1">
                ⚕️ For educational purposes only. Not a substitute for professional medical advice.
              </p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Empty State */}
      {!loading && !response && !error && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
          className="text-center py-16"
        >
          <div className="w-16 h-16 mx-auto mb-4 rounded-2xl bg-white/[0.03] border border-white/[0.06]
                          flex items-center justify-center">
            <Bot className="w-8 h-8 text-white/10" />
          </div>
          <p className="text-sm text-white/20 font-medium">Ask a health question to get started</p>
          <p className="text-xs text-white/10 mt-1">The AI assistant will analyze your query using multiple agents</p>
        </motion.div>
      )}
    </motion.div>
  );
}
