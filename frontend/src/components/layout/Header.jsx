import { Activity, Wifi, WifiOff } from 'lucide-react';
import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { checkApiHealth } from '../../lib/api';

export default function Header() {
  const [apiOnline, setApiOnline] = useState(null);

  useEffect(() => {
    const check = async () => {
      const ok = await checkApiHealth();
      setApiOnline(ok);
    };
    check();
    const interval = setInterval(check, 30000);
    return () => clearInterval(interval);
  }, []);

  const now = new Date();
  const greeting = now.getHours() < 12 ? 'Good Morning' : now.getHours() < 18 ? 'Good Afternoon' : 'Good Evening';

  return (
    <motion.header
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: 0.1 }}
      className="flex items-center justify-between mb-8"
    >
      <div>
        <h2 className="text-xl font-bold text-white/90 tracking-tight">{greeting} 👋</h2>
        <p className="text-xs text-white/30 mt-0.5">
          {now.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' })}
        </p>
      </div>

      <div className="flex items-center gap-3">
        {/* API Status */}
        <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full text-[0.7rem] font-medium
                         border transition-all duration-300
                         ${apiOnline === true
                           ? 'bg-emerald-500/8 text-emerald-400 border-emerald-500/15'
                           : apiOnline === false
                             ? 'bg-red-500/8 text-red-400 border-red-500/15'
                             : 'bg-white/5 text-white/30 border-white/8'}`}>
          {apiOnline === true ? (
            <><Wifi className="w-3 h-3" /> API Connected</>
          ) : apiOnline === false ? (
            <><WifiOff className="w-3 h-3" /> API Offline</>
          ) : (
            <><Activity className="w-3 h-3 animate-spin" /> Checking...</>
          )}
        </div>
      </div>
    </motion.header>
  );
}
