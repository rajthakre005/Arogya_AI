import { motion } from 'framer-motion';
import { useState, useEffect } from 'react';
import {
  Footprints, Flame, Moon, HeartPulse, Droplets, Pill, Target, BarChart3,
  TrendingUp, TrendingDown, Minus, Activity, Sparkles, ArrowRight
} from 'lucide-react';
import { getMetricsSummary, getMedications, getHealthGoals } from '../lib/api';

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.08 } }
};

const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0, transition: { duration: 0.5, ease: [0.25, 0.46, 0.45, 0.94] } }
};

function HealthScoreRing({ score = 78 }) {
  const radius = 54;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;
  const color = score >= 80 ? '#10b981' : score >= 60 ? '#f59e0b' : '#ef4444';

  return (
    <div className="relative w-36 h-36 flex items-center justify-center">
      <svg className="w-full h-full" viewBox="0 0 128 128">
        <circle cx="64" cy="64" r={radius} fill="none" stroke="rgba(255,255,255,0.04)" strokeWidth="8" />
        <circle
          cx="64" cy="64" r={radius}
          fill="none" stroke={color} strokeWidth="8"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          className="progress-ring-circle"
          style={{ filter: `drop-shadow(0 0 8px ${color}40)` }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-3xl font-bold text-white/90">{score}</span>
        <span className="text-[0.6rem] text-white/30 font-medium uppercase tracking-wider">Health Score</span>
      </div>
    </div>
  );
}

function StatCard({ icon: Icon, label, value, unit, trend, color }) {
  const trendIcon = trend === 'up' ? TrendingUp : trend === 'down' ? TrendingDown : Minus;
  const TrendIcon = trendIcon;
  const trendColor = trend === 'up' ? 'text-emerald-400' : trend === 'down' ? 'text-red-400' : 'text-white/20';

  return (
    <motion.div variants={item} className="glass-card glass-card-interactive stat-card p-4" style={{ color }}>
      <div className="flex items-start justify-between mb-3">
        <div className={`w-8 h-8 rounded-lg flex items-center justify-center`}
             style={{ background: `${color}12`, border: `1px solid ${color}18` }}>
          <Icon className="w-4 h-4" style={{ color }} />
        </div>
        <TrendIcon className={`w-3.5 h-3.5 ${trendColor}`} />
      </div>
      <p className="text-xl font-bold text-white/90">{value}<span className="text-xs font-normal text-white/30 ml-1">{unit}</span></p>
      <p className="text-[0.7rem] text-white/30 mt-0.5">{label}</p>
    </motion.div>
  );
}

export default function Dashboard({ onNavigate }) {
  const [metrics, setMetrics] = useState([]);
  const [meds, setMeds] = useState([]);
  const [goals, setGoals] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const [m, med, g] = await Promise.all([
          getMetricsSummary(7).catch(() => ({ metrics: [] })),
          getMedications().catch(() => ({ medications: [] })),
          getHealthGoals().catch(() => ({ goals: [] })),
        ]);
        setMetrics(m.metrics || []);
        setMeds(med.medications || []);
        setGoals(g.goals || []);
      } catch (e) { console.error(e); }
      setLoading(false);
    }
    load();
  }, []);

  const latest = metrics[0] || {};
  const avgSteps = metrics.length > 0 ? Math.round(metrics.reduce((s, m) => s + (m.steps || 0), 0) / metrics.length) : 0;
  const avgSleep = metrics.length > 0 ? (metrics.reduce((s, m) => s + (m.sleep_hours || 0), 0) / metrics.length).toFixed(1) : '0';
  const avgHR = metrics.length > 0 ? Math.round(metrics.reduce((s, m) => s + (m.heart_rate || 0), 0) / metrics.length) : 0;
  const avgCal = metrics.length > 0 ? Math.round(metrics.reduce((s, m) => s + (m.calories || 0), 0) / metrics.length) : 0;

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="skeleton h-48 w-full" />
        <div className="grid grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => <div key={i} className="skeleton h-28" />)}
        </div>
      </div>
    );
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-6">
      {/* Hero Section */}
      <motion.div variants={item} className="glass-card p-6 flex items-center gap-8">
        <HealthScoreRing score={metrics.length > 0 ? Math.min(Math.round(avgSteps / 100 + avgHR * 0.2 + parseFloat(avgSleep) * 5), 100) : 0} />
        <div className="flex-1">
          <h3 className="text-lg font-bold text-white/90 mb-1 flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-amber-400" /> Health Overview
          </h3>
          <p className="text-sm text-white/40 mb-4 leading-relaxed">
            {metrics.length > 0
              ? `Based on your last ${metrics.length} day(s) of data. Tracking ${meds.length} medication(s) and ${goals.length} goal(s).`
              : 'No health data yet. Start recording your daily metrics to see insights here.'}
          </p>
          <div className="flex gap-2">
            <button onClick={() => onNavigate('query')} className="btn-primary text-xs">
              <Activity className="w-3.5 h-3.5" /> Ask AI Assistant
            </button>
            <button onClick={() => onNavigate('metrics')} className="btn-secondary text-xs">
              Record Metrics <ArrowRight className="w-3 h-3" />
            </button>
          </div>
        </div>
      </motion.div>

      {/* Metrics Section (Only show if metrics exist) */}
      {metrics.length > 0 ? (
        <>
          {/* Stat Cards */}
          <motion.div variants={container} className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <StatCard icon={Footprints} label="Avg Daily Steps" value={avgSteps.toLocaleString()} unit="" trend="up" color="#00d2ff" />
            <StatCard icon={Flame} label="Avg Calories" value={avgCal.toLocaleString()} unit="kcal" trend="up" color="#f59e0b" />
            <StatCard icon={Moon} label="Avg Sleep" value={avgSleep} unit="hrs" trend={parseFloat(avgSleep) >= 7 ? 'up' : 'down'} color="#7c3aed" />
            <StatCard icon={HeartPulse} label="Avg Heart Rate" value={avgHR} unit="bpm" trend={avgHR <= 80 ? 'up' : 'down'} color="#ef4444" />
          </motion.div>

          {/* Bottom Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {/* Recent Metrics Chart */}
            <motion.div variants={item} className="glass-card p-5">
              <h4 className="text-sm font-semibold text-white/70 mb-4 flex items-center gap-2">
                <BarChart3 className="w-4 h-4 text-cyan-400" /> Steps (Last {metrics.length} Days)
              </h4>
              <div className="flex items-end gap-2 h-28">
                {[...metrics].reverse().map((m, i) => {
                  const maxSteps = Math.max(...metrics.map(x => x.steps || 0), 1);
                  const height = ((m.steps || 0) / maxSteps) * 100;
                  return (
                    <div key={i} className="flex-1 flex flex-col items-center gap-1">
                      <motion.div
                        initial={{ height: 0 }}
                        animate={{ height: `${height}%` }}
                        transition={{ duration: 0.6, delay: i * 0.05 }}
                        className="chart-bar w-full bg-gradient-to-t from-cyan-500/60 to-cyan-400/30"
                      />
                      <span className="text-[0.55rem] text-white/20">{m.metric_date?.slice(5)}</span>
                    </div>
                  );
                })}
              </div>
            </motion.div>

            {/* Active Medications */}
            <motion.div variants={item} className="glass-card p-5">
              <h4 className="text-sm font-semibold text-white/70 mb-4 flex items-center gap-2">
                <Pill className="w-4 h-4 text-emerald-400" /> Active Medications
              </h4>
              {meds.length > 0 ? (
                <div className="space-y-2">
                  {meds.slice(0, 4).map((med) => (
                    <div key={med.id} className="flex items-center gap-3 p-2 rounded-lg bg-white/[0.02] border border-white/[0.04]">
                      <div className="w-7 h-7 rounded-lg bg-emerald-500/10 flex items-center justify-center">
                        <Pill className="w-3.5 h-3.5 text-emerald-400" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-xs font-medium text-white/70 truncate">{med.medicine_name}</p>
                        <p className="text-[0.6rem] text-white/25">{med.dosage} · {med.schedule}</p>
                      </div>
                      <span className="badge badge-success">Active</span>
                    </div>
                  ))}
                  {meds.length > 4 && <p className="text-[0.65rem] text-white/20 text-center">+{meds.length - 4} more</p>}
                </div>
              ) : (
                <div className="text-center py-6">
                  <p className="text-xs text-white/20">No active medications</p>
                  <button onClick={() => onNavigate('medications')} className="btn-secondary text-[0.65rem] mt-2 px-3 py-1">
                    Add Medication
                  </button>
                </div>
              )}
            </motion.div>
          </div>
        </>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {/* Empty State Card */}
          <motion.div variants={item} className="glass-card p-6 flex flex-col items-center justify-center text-center space-y-4 min-h-[220px]">
            <div className="w-12 h-12 rounded-xl bg-cyan-500/10 border border-cyan-500/15 flex items-center justify-center">
              <Activity className="w-6 h-6 text-cyan-400" />
            </div>
            <div className="max-w-sm space-y-1">
              <h4 className="text-sm font-semibold text-white/85">No Health Metrics Yet</h4>
              <p className="text-xs text-white/35 leading-relaxed">
                Your stats and charts will show up here once you enter your first daily health metric (steps, heart rate, sleep, calories).
              </p>
            </div>
            <button onClick={() => onNavigate('metrics')} className="btn-primary text-xs px-4 py-2">
              Record Daily Metrics
            </button>
          </motion.div>

          {/* Active Medications List (always visible) */}
          <motion.div variants={item} className="glass-card p-5 flex flex-col justify-between min-h-[220px]">
            <div>
              <h4 className="text-sm font-semibold text-white/70 mb-4 flex items-center gap-2">
                <Pill className="w-4 h-4 text-emerald-400" /> Active Medications
              </h4>
              {meds.length > 0 ? (
                <div className="space-y-2">
                  {meds.slice(0, 3).map((med) => (
                    <div key={med.id} className="flex items-center gap-3 p-2 rounded-lg bg-white/[0.02] border border-white/[0.04]">
                      <div className="w-7 h-7 rounded-lg bg-emerald-500/10 flex items-center justify-center">
                        <Pill className="w-3.5 h-3.5 text-emerald-400" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-xs font-medium text-white/70 truncate">{med.medicine_name}</p>
                        <p className="text-[0.6rem] text-white/25">{med.dosage} · {med.schedule}</p>
                      </div>
                      <span className="badge badge-success">Active</span>
                    </div>
                  ))}
                  {meds.length > 3 && <p className="text-[0.65rem] text-white/20 text-center">+{meds.length - 3} more</p>}
                </div>
              ) : (
                <div className="text-center py-6">
                  <p className="text-xs text-white/20">No active medications tracked yet</p>
                </div>
              )}
            </div>
            <button onClick={() => onNavigate('medications')} className="btn-secondary text-xs w-full mt-4">
              Manage Medications
            </button>
          </motion.div>
        </div>
      )}
    </motion.div>
  );
}
