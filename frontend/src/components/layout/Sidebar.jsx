import { motion } from 'framer-motion';
import {
  Activity, MessageSquareHeart, Pill, BarChart3, Target,
  LayoutDashboard, ChevronRight, Sparkles, Zap, Heart
} from 'lucide-react';

const NAV_ITEMS = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'query', label: 'AI Assistant', icon: MessageSquareHeart },
  { id: 'medication', label: 'Medications', icon: Pill },
  { id: 'metrics', label: 'Health Metrics', icon: BarChart3 },
  { id: 'goals', label: 'Health Goals', icon: Target },
];

const SAMPLE_QUERIES = [
  "I've been having frequent headaches lately",
  "What should I know about managing blood pressure?",
  "I feel fatigued and can't sleep well",
  "How can I improve my daily fitness routine?",
];

export default function Sidebar({ activePage, onPageChange, onSampleQuery }) {
  return (
    <motion.aside
      initial={{ x: -280, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      transition={{ duration: 0.5, ease: [0.25, 0.46, 0.45, 0.94] }}
      className="fixed left-0 top-0 bottom-0 w-[280px] z-40
                 border-r border-white/[0.04] flex flex-col"
      style={{ background: 'rgba(10, 11, 20, 0.95)', backdropFilter: 'blur(24px)' }}
    >
      {/* Logo */}
      <div className="px-5 pt-6 pb-5">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl flex items-center justify-center
                          bg-gradient-to-br from-cyan-500/20 to-purple-500/20
                          border border-cyan-500/20">
            <Heart className="w-4.5 h-4.5 text-cyan-400" />
          </div>
          <div>
            <h1 className="text-sm font-bold tracking-tight">
              <span className="gradient-text">Arogya AI</span>
            </h1>
            <p className="text-[0.6rem] text-white/25 font-medium tracking-wide uppercase">
              Healthcare Monitor
            </p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="px-3 flex-1">
        <p className="text-[0.6rem] font-semibold text-white/20 uppercase tracking-wider px-2.5 mb-2">
          Navigation
        </p>
        <div className="space-y-0.5">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = activePage === item.id;
            return (
              <button
                key={item.id}
                onClick={() => onPageChange(item.id)}
                className={`sidebar-nav-item w-full ${isActive ? 'active' : ''}`}
              >
                <Icon className="w-4 h-4 flex-shrink-0" />
                <span>{item.label}</span>
                {isActive && (
                  <motion.div
                    layoutId="nav-indicator"
                    className="ml-auto"
                    transition={{ type: 'spring', stiffness: 400, damping: 30 }}
                  >
                    <ChevronRight className="w-3.5 h-3.5 text-cyan-400/60" />
                  </motion.div>
                )}
              </button>
            );
          })}
        </div>

        {/* Sample Queries */}
        <div className="mt-8">
          <p className="text-[0.6rem] font-semibold text-white/20 uppercase tracking-wider px-2.5 mb-2.5 flex items-center gap-1.5">
            <Sparkles className="w-3 h-3" /> Quick queries
          </p>
          <div className="space-y-1">
            {SAMPLE_QUERIES.map((q, i) => (
              <button
                key={i}
                onClick={() => onSampleQuery(q)}
                className="w-full text-left px-2.5 py-2 rounded-lg text-[0.72rem] text-white/30
                           hover:text-white/60 hover:bg-white/[0.03] transition-all duration-200
                           leading-relaxed line-clamp-2"
              >
                "{q}"
              </button>
            ))}
          </div>
        </div>
      </nav>

      {/* Status Footer */}
      <div className="px-4 py-4 border-t border-white/[0.04]">
        <div className="flex items-center gap-2.5">
          <div className="relative">
            <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse-dot" />
          </div>
          <div>
            <p className="text-[0.68rem] text-white/40 font-medium">System Online</p>
            <p className="text-[0.58rem] text-white/15">GPT-OSS-120B via Groq</p>
          </div>
          <Zap className="w-3 h-3 text-amber-400/30 ml-auto" />
        </div>
      </div>
    </motion.aside>
  );
}
