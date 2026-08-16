import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  BarChart3, Footprints, Flame, Moon, HeartPulse, Droplets, Weight, Plus, Loader2,
  Trash2, X, AlertTriangle, Table2, ChartArea, Stethoscope
} from 'lucide-react';
import { recordMetrics, getMetricsSummary, deleteMetric } from '../lib/api';

const container = { hidden: { opacity: 0 }, show: { opacity: 1, transition: { staggerChildren: 0.06 } } };
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0 } };

const METRICS = [
  { key: 'steps', label: 'Steps', icon: Footprints, color: '#00d2ff', unit: '' },
  { key: 'calories', label: 'Calories', icon: Flame, color: '#f59e0b', unit: 'kcal' },
  { key: 'sleep_hours', label: 'Sleep', icon: Moon, color: '#7c3aed', unit: 'hrs' },
  { key: 'heart_rate', label: 'Heart Rate', icon: HeartPulse, color: '#ef4444', unit: 'bpm' },
  { key: 'weight', label: 'Weight', icon: Weight, color: '#14b8a6', unit: 'kg' },
  { key: 'water_intake', label: 'Water', icon: Droplets, color: '#3b82f6', unit: 'L' },
];

function ConfirmModal({ message, onConfirm, onCancel }) {
  return (
    <motion.div
      initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
      className="fixed inset-0 z-50 flex items-center justify-center"
      style={{ background: 'rgba(0,0,0,0.6)', backdropFilter: 'blur(6px)' }}
      onClick={onCancel}
    >
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: 0.9, opacity: 0 }}
        className="glass-card p-6 max-w-sm w-full mx-4 space-y-4"
        style={{ background: 'rgba(15, 16, 34, 0.95)' }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-red-500/10 border border-red-500/15 flex items-center justify-center">
            <AlertTriangle className="w-5 h-5 text-red-400" />
          </div>
          <h3 className="text-sm font-semibold text-white/85">Confirm Delete</h3>
        </div>
        <p className="text-xs text-white/50 leading-relaxed">{message}</p>
        <div className="flex gap-2 justify-end">
          <button onClick={onCancel} className="btn-secondary text-xs">Cancel</button>
          <button onClick={onConfirm} className="btn-danger text-xs">
            <Trash2 className="w-3 h-3" /> Delete
          </button>
        </div>
      </motion.div>
    </motion.div>
  );
}

export default function HealthMetrics({ onNavigate }) {
  const [metrics, setMetrics] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [showForm, setShowForm] = useState(false);
  const [viewMode, setViewMode] = useState('charts'); // 'charts' or 'table'
  const [deletingId, setDeletingId] = useState(null);
  const [confirmDelete, setConfirmDelete] = useState(null);
  const today = new Date().toISOString().split('T')[0];
  const [form, setForm] = useState({
    metric_date: today, steps: '', calories: '', sleep_hours: '',
    heart_rate: '', weight: '', blood_pressure: '', water_intake: ''
  });

  const fetchMetrics = async () => {
    try { const d = await getMetricsSummary(30); setMetrics(d.metrics || []); } catch (e) { console.error(e); }
    setLoading(false);
  };
  useEffect(() => { fetchMetrics(); }, []);

  const handleSubmit = async (e) => {
    e.preventDefault(); setSubmitting(true);
    try {
      await recordMetrics({ ...form, steps: +form.steps||0, calories: +form.calories||0,
        sleep_hours: +form.sleep_hours||0, heart_rate: +form.heart_rate||0,
        weight: +form.weight||0, water_intake: +form.water_intake||0 });
      setShowForm(false);
      setForm({ metric_date: today, steps: '', calories: '', sleep_hours: '',
        heart_rate: '', weight: '', blood_pressure: '', water_intake: '' });
      await fetchMetrics();
    } catch (err) { console.error(err); }
    setSubmitting(false);
  };

  const handleDelete = async (id) => {
    setDeletingId(id);
    try { await deleteMetric(id); await fetchMetrics(); } catch (err) { console.error(err); }
    setDeletingId(null);
    setConfirmDelete(null);
  };

  const avg = (k) => metrics.length ? metrics.reduce((s,m) => s+(m[k]||0), 0)/metrics.length : 0;

  if (loading) return <div className="space-y-4">{[...Array(3)].map((_,i)=><div key={i} className="skeleton h-24"/>)}</div>;

  return (
    <motion.div initial={{opacity:0,y:20}} animate={{opacity:1,y:0}} exit={{opacity:0}} className="max-w-5xl mx-auto space-y-6">

      {/* Confirm Delete Modal */}
      <AnimatePresence>
        {confirmDelete && (
          <ConfirmModal
            message={`Delete health metrics for ${confirmDelete.metric_date}? This action cannot be undone.`}
            onConfirm={() => handleDelete(confirmDelete.id)}
            onCancel={() => setConfirmDelete(null)}
          />
        )}
      </AnimatePresence>

      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white/90 flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-cyan-400"/> Health Metrics
          </h2>
          <p className="text-xs text-white/30 mt-0.5">{metrics.length} record(s)</p>
        </div>
        <div className="flex items-center gap-2">
          {/* View Toggle */}
          <div className="flex rounded-lg border border-white/[0.08] overflow-hidden">
            <button
              onClick={() => setViewMode('charts')}
              className={`px-3 py-1.5 text-xs font-medium transition-all flex items-center gap-1.5
                ${viewMode === 'charts' ? 'bg-cyan-500/15 text-cyan-400' : 'text-white/30 hover:text-white/50'}`}
            >
              <ChartArea className="w-3 h-3" /> Charts
            </button>
            <button
              onClick={() => setViewMode('table')}
              className={`px-3 py-1.5 text-xs font-medium transition-all flex items-center gap-1.5
                ${viewMode === 'table' ? 'bg-cyan-500/15 text-cyan-400' : 'text-white/30 hover:text-white/50'}`}
            >
              <Table2 className="w-3 h-3" /> Records
            </button>
          </div>
          {onNavigate && (
            <button onClick={() => onNavigate('query')} className="btn-secondary text-xs">
              <Stethoscope className="w-3.5 h-3.5" /> AI Insights
            </button>
          )}
          <button onClick={()=>setShowForm(!showForm)} className={showForm?'btn-secondary':'btn-primary'}>
            {showForm ? <><X className="w-3.5 h-3.5"/> Cancel</> : <><Plus className="w-3.5 h-3.5"/> Record Today</>}
          </button>
        </div>
      </div>

      {/* Add Form */}
      <AnimatePresence>
        {showForm && (
          <motion.form initial={{opacity:0, height:0}} animate={{opacity:1, height:'auto'}} exit={{opacity:0, height:0}}
            transition={{duration:0.3}} onSubmit={handleSubmit} className="glass-card p-5 glow-cyan space-y-4">
            <h3 className="text-sm font-semibold text-white/70">Record Daily Metrics</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              <input className="input-dark" type="date" value={form.metric_date} onChange={e=>setForm({...form,metric_date:e.target.value})}/>
              <input className="input-dark" type="number" placeholder="Steps" value={form.steps} onChange={e=>setForm({...form,steps:e.target.value})}/>
              <input className="input-dark" type="number" placeholder="Calories" value={form.calories} onChange={e=>setForm({...form,calories:e.target.value})}/>
              <input className="input-dark" type="number" step="0.1" placeholder="Sleep (hrs)" value={form.sleep_hours} onChange={e=>setForm({...form,sleep_hours:e.target.value})}/>
              <input className="input-dark" type="number" placeholder="Heart Rate" value={form.heart_rate} onChange={e=>setForm({...form,heart_rate:e.target.value})}/>
              <input className="input-dark" type="number" step="0.1" placeholder="Weight (kg)" value={form.weight} onChange={e=>setForm({...form,weight:e.target.value})}/>
              <input className="input-dark" placeholder="Blood Pressure" value={form.blood_pressure} onChange={e=>setForm({...form,blood_pressure:e.target.value})}/>
              <input className="input-dark" type="number" step="0.1" placeholder="Water (L)" value={form.water_intake} onChange={e=>setForm({...form,water_intake:e.target.value})}/>
            </div>
            <button type="submit" disabled={submitting} className="btn-primary">
              {submitting?<Loader2 className="w-3.5 h-3.5 animate-spin"/>:<Plus className="w-3.5 h-3.5"/>}
              {submitting?'Recording...':'Record Metrics'}
            </button>
          </motion.form>
        )}
      </AnimatePresence>

      {/* Averages */}
      <motion.div variants={container} initial="hidden" animate="show" className="grid grid-cols-3 lg:grid-cols-6 gap-3">
        {METRICS.map(cfg=>{
          const v = avg(cfg.key);
          const d = ['sleep_hours','weight','water_intake'].includes(cfg.key)?v.toFixed(1):Math.round(v).toLocaleString();
          return (
            <motion.div key={cfg.key} variants={item} className="glass-card glass-card-interactive p-3.5 text-center" style={{color:cfg.color}}>
              <cfg.icon className="w-4 h-4 mx-auto mb-2" style={{color:cfg.color,opacity:0.7}}/>
              <p className="text-lg font-bold text-white/85">{d}</p>
              <p className="text-[0.6rem] text-white/25 mt-0.5">{cfg.label}</p>
            </motion.div>
          );
        })}
      </motion.div>

      {/* Charts View */}
      {viewMode === 'charts' && metrics.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {[
            {key:'steps',label:'Daily Steps',icon:Footprints,gradient:'from-cyan-500/60 to-cyan-400/30'},
            {key:'sleep_hours',label:'Sleep Hours',icon:Moon,gradient:'from-purple-500/60 to-purple-400/30'},
            {key:'heart_rate',label:'Heart Rate',icon:HeartPulse,gradient:'from-red-500/60 to-red-400/30'},
            {key:'water_intake',label:'Water Intake',icon:Droplets,gradient:'from-blue-500/60 to-blue-400/30'}
          ].map(ch=>(
            <motion.div key={ch.key} variants={item} initial="hidden" animate="show" className="glass-card p-5">
              <h4 className="text-sm font-semibold text-white/60 mb-4 flex items-center gap-2">
                <ch.icon className="w-4 h-4 opacity-70"/> {ch.label}
              </h4>
              <div className="flex items-end gap-1.5 h-32">
                {[...metrics].slice(0,14).reverse().map((m,i)=>{
                  const mx = Math.max(...metrics.slice(0,14).map(x=>x[ch.key]||0),1);
                  const h = ((m[ch.key]||0)/mx)*100;
                  return (
                    <div key={i} className="flex-1 flex flex-col items-center gap-1 group">
                      <div className="tooltip-wrapper w-full flex justify-center">
                        <motion.div initial={{height:0}} animate={{height:`${h}%`}} transition={{duration:0.6,delay:i*0.04}}
                          className={`chart-bar w-full bg-gradient-to-t ${ch.gradient}`}/>
                        <span className="tooltip-text">{m[ch.key]} {ch.key === 'sleep_hours' ? 'hrs' : ''}</span>
                      </div>
                      <span className="text-[0.5rem] text-white/15">{m.metric_date?.slice(5)}</span>
                    </div>
                  );
                })}
              </div>
            </motion.div>
          ))}
        </div>
      )}

      {/* Table View */}
      {viewMode === 'table' && metrics.length > 0 && (
        <motion.div initial={{opacity:0}} animate={{opacity:1}} className="glass-card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-white/[0.06]">
                  <th className="text-left py-3 px-4 text-white/40 font-semibold">Date</th>
                  <th className="text-right py-3 px-3 text-white/40 font-semibold">Steps</th>
                  <th className="text-right py-3 px-3 text-white/40 font-semibold">Cal</th>
                  <th className="text-right py-3 px-3 text-white/40 font-semibold">Sleep</th>
                  <th className="text-right py-3 px-3 text-white/40 font-semibold">HR</th>
                  <th className="text-right py-3 px-3 text-white/40 font-semibold">Weight</th>
                  <th className="text-right py-3 px-3 text-white/40 font-semibold">BP</th>
                  <th className="text-right py-3 px-3 text-white/40 font-semibold">Water</th>
                  <th className="text-center py-3 px-3 text-white/40 font-semibold w-16"></th>
                </tr>
              </thead>
              <tbody>
                {metrics.map((m) => (
                  <tr key={m.id} className="border-b border-white/[0.03] hover:bg-white/[0.02] transition-colors group">
                    <td className="py-2.5 px-4 text-white/60 font-medium">{m.metric_date}</td>
                    <td className="py-2.5 px-3 text-right text-cyan-400/80 font-mono">{(m.steps||0).toLocaleString()}</td>
                    <td className="py-2.5 px-3 text-right text-amber-400/80 font-mono">{(m.calories||0).toLocaleString()}</td>
                    <td className="py-2.5 px-3 text-right text-purple-400/80 font-mono">{m.sleep_hours || '—'}</td>
                    <td className="py-2.5 px-3 text-right text-red-400/80 font-mono">{m.heart_rate || '—'}</td>
                    <td className="py-2.5 px-3 text-right text-teal-400/80 font-mono">{m.weight || '—'}</td>
                    <td className="py-2.5 px-3 text-right text-white/40">{m.blood_pressure || '—'}</td>
                    <td className="py-2.5 px-3 text-right text-blue-400/80 font-mono">{m.water_intake || '—'}</td>
                    <td className="py-2.5 px-3 text-center">
                      <button
                        onClick={() => setConfirmDelete(m)}
                        disabled={deletingId === m.id}
                        className="opacity-0 group-hover:opacity-100 transition-opacity duration-200
                                   w-6 h-6 rounded-lg flex items-center justify-center mx-auto
                                   hover:bg-red-500/10 border border-transparent hover:border-red-500/20"
                        title="Delete record"
                      >
                        {deletingId === m.id
                          ? <Loader2 className="w-3 h-3 text-red-400 animate-spin" />
                          : <Trash2 className="w-3 h-3 text-red-400/60 hover:text-red-400" />}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </motion.div>
      )}

      {metrics.length===0 && !showForm && (
        <div className="text-center py-16">
          <div className="w-14 h-14 mx-auto mb-3 rounded-2xl bg-white/[0.03] border border-white/[0.06] flex items-center justify-center">
            <BarChart3 className="w-7 h-7 text-white/10"/>
          </div>
          <p className="text-sm text-white/20">No health metrics recorded</p>
          <p className="text-xs text-white/10 mt-1">Start recording daily metrics to see trends</p>
        </div>
      )}
    </motion.div>
  );
}
