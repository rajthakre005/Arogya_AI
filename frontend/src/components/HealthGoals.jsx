import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Target, Plus, Loader2, X, Calendar, Trophy, Trash2, AlertTriangle, Stethoscope } from 'lucide-react';
import { addHealthGoal, getHealthGoals, deleteHealthGoal } from '../lib/api';

const container = { hidden: { opacity: 0 }, show: { opacity: 1, transition: { staggerChildren: 0.06 } } };
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0 } };

const GOAL_COLORS = {
  daily_steps: '#00d2ff', sleep_hours: '#7c3aed', water_intake: '#3b82f6',
  weight: '#14b8a6', calories: '#f59e0b', default: '#10b981'
};

function ProgressRing({ progress = 0, color = '#10b981', size = 64 }) {
  const r = (size - 8) / 2;
  const c = 2 * Math.PI * r;
  const offset = c - (Math.min(progress, 100) / 100) * c;
  return (
    <div className="relative" style={{ width: size, height: size }}>
      <svg className="w-full h-full" viewBox={`0 0 ${size} ${size}`}>
        <circle cx={size/2} cy={size/2} r={r} fill="none" stroke="rgba(255,255,255,0.04)" strokeWidth="5"/>
        <circle cx={size/2} cy={size/2} r={r} fill="none" stroke={color} strokeWidth="5"
          strokeLinecap="round" strokeDasharray={c} strokeDashoffset={offset}
          className="progress-ring-circle" style={{filter:`drop-shadow(0 0 6px ${color}40)`}}/>
      </svg>
      <div className="absolute inset-0 flex items-center justify-center">
        <span className="text-xs font-bold text-white/70">{Math.round(progress)}%</span>
      </div>
    </div>
  );
}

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

export default function HealthGoals({ onNavigate }) {
  const [goals, setGoals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [deletingId, setDeletingId] = useState(null);
  const [confirmDelete, setConfirmDelete] = useState(null);
  const [form, setForm] = useState({ goal_type: '', target_value: '', unit: '', target_date: '', notes: '' });

  const fetchGoals = async () => {
    try { const d = await getHealthGoals(); setGoals(d.goals || []); } catch(e) { console.error(e); }
    setLoading(false);
  };
  useEffect(() => { fetchGoals(); }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.goal_type.trim() || !form.target_value.trim()) return;
    setSubmitting(true);
    try {
      await addHealthGoal(form);
      setForm({ goal_type: '', target_value: '', unit: '', target_date: '', notes: '' });
      setShowForm(false);
      await fetchGoals();
    } catch(e) { console.error(e); }
    setSubmitting(false);
  };

  const handleDelete = async (id) => {
    setDeletingId(id);
    try { await deleteHealthGoal(id); await fetchGoals(); } catch (err) { console.error(err); }
    setDeletingId(null);
    setConfirmDelete(null);
  };

  if (loading) return <div className="space-y-4">{[...Array(3)].map((_,i)=><div key={i} className="skeleton h-20"/>)}</div>;

  return (
    <motion.div initial={{opacity:0,y:20}} animate={{opacity:1,y:0}} exit={{opacity:0}} className="max-w-4xl mx-auto space-y-6">

      {/* Confirm Delete Modal */}
      <AnimatePresence>
        {confirmDelete && (
          <ConfirmModal
            message={`Delete the "${confirmDelete.goal_type?.replace(/_/g,' ')}" health goal? This action cannot be undone.`}
            onConfirm={() => handleDelete(confirmDelete.id)}
            onCancel={() => setConfirmDelete(null)}
          />
        )}
      </AnimatePresence>

      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white/90 flex items-center gap-2">
            <Target className="w-5 h-5 text-amber-400"/> Health Goals
          </h2>
          <p className="text-xs text-white/30 mt-0.5">{goals.length} active goal{goals.length!==1?'s':''}</p>
        </div>
        <div className="flex gap-2">
          {onNavigate && (
            <button onClick={() => onNavigate('query')} className="btn-secondary text-xs">
              <Stethoscope className="w-3.5 h-3.5" /> AI Recommendations
            </button>
          )}
          <button onClick={()=>setShowForm(!showForm)} className={showForm?'btn-secondary':'btn-primary'}>
            {showForm?<><X className="w-3.5 h-3.5"/> Cancel</>:<><Plus className="w-3.5 h-3.5"/> Add Goal</>}
          </button>
        </div>
      </div>

      {/* Add Form */}
      <AnimatePresence>
        {showForm && (
          <motion.form initial={{opacity:0, height:0}} animate={{opacity:1, height:'auto'}} exit={{opacity:0, height:0}}
            transition={{duration:0.3}} onSubmit={handleSubmit} className="glass-card p-5 glow-amber space-y-4">
            <h3 className="text-sm font-semibold text-white/70 flex items-center gap-2">
              <Trophy className="w-4 h-4 text-amber-400"/> New Health Goal
            </h3>
            <div className="grid grid-cols-2 gap-3">
              <select className="input-dark" required value={form.goal_type} onChange={e=>setForm({...form,goal_type:e.target.value})}>
                <option value="">Select goal type</option>
                <option value="daily_steps">Daily Steps</option>
                <option value="sleep_hours">Sleep Hours</option>
                <option value="water_intake">Water Intake</option>
                <option value="weight">Target Weight</option>
                <option value="calories">Daily Calories</option>
                <option value="exercise">Exercise Minutes</option>
              </select>
              <input className="input-dark" placeholder="Target value *" required value={form.target_value} onChange={e=>setForm({...form,target_value:e.target.value})}/>
              <input className="input-dark" placeholder="Unit (e.g. steps, hrs)" value={form.unit} onChange={e=>setForm({...form,unit:e.target.value})}/>
              <input className="input-dark" type="date" placeholder="Target date" value={form.target_date} onChange={e=>setForm({...form,target_date:e.target.value})}/>
            </div>
            <input className="input-dark" placeholder="Notes (optional)" value={form.notes} onChange={e=>setForm({...form,notes:e.target.value})}/>
            <button type="submit" disabled={submitting} className="btn-primary">
              {submitting?<Loader2 className="w-3.5 h-3.5 animate-spin"/>:<Plus className="w-3.5 h-3.5"/>}
              {submitting?'Creating...':'Create Goal'}
            </button>
          </motion.form>
        )}
      </AnimatePresence>

      {/* Goal Cards */}
      {goals.length > 0 ? (
        <motion.div variants={container} initial="hidden" animate="show" className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {goals.map((goal) => {
            const color = GOAL_COLORS[goal.goal_type] || GOAL_COLORS.default;
            const progress = goal.current_value ? Math.min((parseFloat(goal.current_value)/parseFloat(goal.target_value))*100, 100) : 0;
            return (
              <motion.div key={goal.id} variants={item} className="glass-card glass-card-interactive p-4 group">
                <div className="flex items-center gap-4">
                  <ProgressRing progress={progress} color={color} size={56}/>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <h4 className="text-sm font-semibold text-white/85 capitalize">{goal.goal_type?.replace(/_/g,' ')}</h4>
                      <span className="badge badge-success">Active</span>
                      <button
                        onClick={() => setConfirmDelete(goal)}
                        disabled={deletingId === goal.id}
                        className="opacity-0 group-hover:opacity-100 transition-opacity duration-200 ml-auto
                                   w-7 h-7 rounded-lg flex items-center justify-center
                                   hover:bg-red-500/10 border border-transparent hover:border-red-500/20"
                        title="Delete goal"
                      >
                        {deletingId === goal.id
                          ? <Loader2 className="w-3.5 h-3.5 text-red-400 animate-spin" />
                          : <Trash2 className="w-3.5 h-3.5 text-red-400/60 hover:text-red-400" />}
                      </button>
                    </div>
                    <p className="text-xs text-white/50">
                      Target: <span className="font-semibold text-white/70">{goal.target_value}</span>
                      {goal.unit && <span className="text-white/30"> {goal.unit}</span>}
                    </p>
                    {goal.target_date && (
                      <p className="text-[0.65rem] text-white/25 flex items-center gap-1 mt-1">
                        <Calendar className="w-3 h-3"/> By {goal.target_date}
                      </p>
                    )}
                    {goal.notes && <p className="text-[0.6rem] text-white/20 mt-1 truncate">{goal.notes}</p>}
                  </div>
                </div>
              </motion.div>
            );
          })}
        </motion.div>
      ) : (
        <div className="text-center py-16">
          <div className="w-14 h-14 mx-auto mb-3 rounded-2xl bg-white/[0.03] border border-white/[0.06] flex items-center justify-center">
            <Target className="w-7 h-7 text-white/10"/>
          </div>
          <p className="text-sm text-white/20">No health goals yet</p>
          <p className="text-xs text-white/10 mt-1">Set your first health goal to start tracking progress</p>
        </div>
      )}
    </motion.div>
  );
}
