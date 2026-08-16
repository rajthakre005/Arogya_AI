import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Pill, Plus, Trash2, Clock, Calendar, X, Loader2, FileText, AlertTriangle, Stethoscope } from 'lucide-react';
import { addMedication, getMedications, deleteMedication } from '../lib/api';

const container = { hidden: { opacity: 0 }, show: { opacity: 1, transition: { staggerChildren: 0.06 } } };
const item = { hidden: { opacity: 0, y: 15 }, show: { opacity: 1, y: 0, transition: { duration: 0.4 } } };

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

export default function MedicationTracker({ onNavigate }) {
  const [meds, setMeds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [deletingId, setDeletingId] = useState(null);
  const [confirmDelete, setConfirmDelete] = useState(null);
  const [form, setForm] = useState({ medicine_name: '', dosage: '', schedule: '', reminder_time: '', notes: '' });

  const fetchMeds = async () => {
    try {
      const data = await getMedications();
      setMeds(data.medications || []);
    } catch (e) { console.error(e); }
    setLoading(false);
  };

  useEffect(() => { fetchMeds(); }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.medicine_name.trim()) return;
    setSubmitting(true);
    try {
      await addMedication(form);
      setForm({ medicine_name: '', dosage: '', schedule: '', reminder_time: '', notes: '' });
      setShowForm(false);
      await fetchMeds();
    } catch (err) { console.error(err); }
    setSubmitting(false);
  };

  const handleDelete = async (id) => {
    setDeletingId(id);
    try {
      await deleteMedication(id);
      await fetchMeds();
    } catch (err) { console.error(err); }
    setDeletingId(null);
    setConfirmDelete(null);
  };

  if (loading) return (
    <div className="space-y-4">
      {[...Array(3)].map((_, i) => <div key={i} className="skeleton h-20" />)}
    </div>
  );

  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.4 }} className="max-w-4xl mx-auto space-y-6">

      {/* Confirm Delete Modal */}
      <AnimatePresence>
        {confirmDelete && (
          <ConfirmModal
            message={`Are you sure you want to delete "${confirmDelete.medicine_name}"? This action cannot be undone.`}
            onConfirm={() => handleDelete(confirmDelete.id)}
            onCancel={() => setConfirmDelete(null)}
          />
        )}
      </AnimatePresence>

      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white/90 flex items-center gap-2">
            <Pill className="w-5 h-5 text-emerald-400" /> Medication Tracker
          </h2>
          <p className="text-xs text-white/30 mt-0.5">{meds.length} active medication{meds.length !== 1 ? 's' : ''}</p>
        </div>
        <div className="flex gap-2">
          {onNavigate && (
            <button onClick={() => onNavigate('query')} className="btn-secondary text-xs">
              <Stethoscope className="w-3.5 h-3.5" /> Ask AI for Recommendations
            </button>
          )}
          <button onClick={() => setShowForm(!showForm)} className={showForm ? 'btn-secondary' : 'btn-primary'}>
            {showForm ? <><X className="w-3.5 h-3.5" /> Cancel</> : <><Plus className="w-3.5 h-3.5" /> Add Medication</>}
          </button>
        </div>
      </div>

      {/* Add Form */}
      <AnimatePresence>
        {showForm && (
          <motion.form
            initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }} transition={{ duration: 0.3 }}
            onSubmit={handleSubmit} className="glass-card p-5 glow-green space-y-4"
          >
            <h3 className="text-sm font-semibold text-white/70 flex items-center gap-2">
              <Plus className="w-4 h-4 text-emerald-400" /> New Medication
            </h3>
            <div className="grid grid-cols-2 gap-3">
              <input className="input-dark col-span-2" placeholder="Medication name *" required
                value={form.medicine_name} onChange={(e) => setForm({ ...form, medicine_name: e.target.value })} />
              <input className="input-dark" placeholder="Dosage (e.g. 500mg)"
                value={form.dosage} onChange={(e) => setForm({ ...form, dosage: e.target.value })} />
              <input className="input-dark" placeholder="Schedule (e.g. Twice daily)"
                value={form.schedule} onChange={(e) => setForm({ ...form, schedule: e.target.value })} />
              <input className="input-dark" placeholder="Reminder time (e.g. 09:00)"
                value={form.reminder_time} onChange={(e) => setForm({ ...form, reminder_time: e.target.value })} />
              <input className="input-dark" placeholder="Notes (optional)"
                value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
            </div>
            <button type="submit" disabled={submitting} className="btn-primary">
              {submitting ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Plus className="w-3.5 h-3.5" />}
              {submitting ? 'Adding...' : 'Add Medication'}
            </button>
          </motion.form>
        )}
      </AnimatePresence>

      {/* Medication Cards */}
      {meds.length > 0 ? (
        <motion.div variants={container} initial="hidden" animate="show" className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {meds.map((med) => (
            <motion.div key={med.id} variants={item} className="glass-card glass-card-interactive p-4 group">
              <div className="flex items-start gap-3">
                <div className="w-10 h-10 rounded-xl bg-emerald-500/10 border border-emerald-500/15
                                flex items-center justify-center flex-shrink-0">
                  <Pill className="w-5 h-5 text-emerald-400" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between mb-1">
                    <h4 className="text-sm font-semibold text-white/85 truncate">{med.medicine_name}</h4>
                    <div className="flex items-center gap-2">
                      <span className="badge badge-success">Active</span>
                      <button
                        onClick={() => setConfirmDelete(med)}
                        disabled={deletingId === med.id}
                        className="opacity-0 group-hover:opacity-100 transition-opacity duration-200
                                   w-7 h-7 rounded-lg flex items-center justify-center
                                   bg-red-500/0 hover:bg-red-500/10 border border-transparent hover:border-red-500/20"
                        title="Delete medication"
                      >
                        {deletingId === med.id
                          ? <Loader2 className="w-3.5 h-3.5 text-red-400 animate-spin" />
                          : <Trash2 className="w-3.5 h-3.5 text-red-400/70 hover:text-red-400" />}
                      </button>
                    </div>
                  </div>
                  {med.dosage && (
                    <p className="text-xs text-white/40 flex items-center gap-1.5 mb-0.5">
                      <FileText className="w-3 h-3" /> {med.dosage}
                    </p>
                  )}
                  {med.schedule && (
                    <p className="text-xs text-white/30 flex items-center gap-1.5 mb-0.5">
                      <Calendar className="w-3 h-3" /> {med.schedule}
                    </p>
                  )}
                  {med.reminder_time && (
                    <p className="text-xs text-white/25 flex items-center gap-1.5">
                      <Clock className="w-3 h-3" /> {med.reminder_time}
                    </p>
                  )}
                  {med.notes && (
                    <p className="text-[0.65rem] text-white/20 mt-1 truncate italic">{med.notes}</p>
                  )}
                </div>
              </div>
            </motion.div>
          ))}
        </motion.div>
      ) : (
        <div className="text-center py-16">
          <div className="w-14 h-14 mx-auto mb-3 rounded-2xl bg-white/[0.03] border border-white/[0.06]
                          flex items-center justify-center">
            <Pill className="w-7 h-7 text-white/10" />
          </div>
          <p className="text-sm text-white/20">No medications tracked yet</p>
          <p className="text-xs text-white/10 mt-1">Add your first medication to start tracking</p>
        </div>
      )}
    </motion.div>
  );
}
