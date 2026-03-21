"""
🔥 ROAST ENGINE - React Components
Modern, accessible component library for the Roast Engine UI
"""

// This would be in TypeScript/JSX format, showing key components:

// ============= hooks/useRoast.ts =============
import { useState, useCallback } from 'react';

export const useRoast = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState(null);

  const roast = useCallback(async (text: string, options = {}) => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/v2/roast', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({
          text,
          roast_level: options.roastLevel || 'medium',
          roast_style: options.roastStyle || 'all',
        })
      });

      if (!response.ok) throw new Error('Roast failed');

      const data = await response.json();
      setResult(data);
      return data;
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unknown error';
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  return { roast, loading, error, result };
};

// ============= hooks/useLeaderboard.ts =============
export const useLeaderboard = () => {
  const [leaderboard, setLeaderboard] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(async () => {
    try {
      const response = await fetch('/api/v2/leaderboard?period=weekly&limit=50', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        }
      });
      const data = await response.json();
      setLeaderboard(data.leaderboard);
    } catch (err) {
      console.error('Failed to load leaderboard:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  return { leaderboard, loading };
};

// ============= components/RoastCard.tsx =============
export const RoastCard = ({ result }) => {
  return (
    <div className="bg-gradient-to-br from-slate-900 to-slate-800 rounded-lg p-6 text-white">
      {/* Score Display */}
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-3xl font-bold">
          💀 {result.score.toFixed(1)}/10
        </h2>
        <div className="flex gap-2">
          <span className={`px-3 py-1 rounded text-sm ${
            result.viral_rating > 0.7 ? 'bg-red-600' : 'bg-orange-600'
          }`}>
            Viral: {(result.viral_rating * 100).toFixed(0)}%
          </span>
        </div>
      </div>

      {/* Main Roast */}
      <div className="mb-6 bg-slate-700 p-4 rounded">
        <p className="text-lg italic">
          "{result.roast_lines?.[0] || 'Generating roast...'}"
        </p>
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-3 gap-3 mb-6">
        <MetricBadge label="Humor" value={result.humor_rating} />
        <MetricBadge label="Brutal" value={result.brutality_rating} />
        <MetricBadge label="Useful" value={result.usefulness_rating} />
      </div>

      {/* Reality Check */}
      <div className="mb-6">
        <h3 className="font-bold text-red-400 mb-2">🔍 Reality Check</h3>
        <ul className="space-y-1 text-sm">
          {result.reality_check?.map((item, i) => (
            <li key={i} className="text-slate-300">• {item}</li>
          ))}
        </ul>
      </div>

      {/* Glow Up Plan */}
      <div className="mb-6">
        <h3 className="font-bold text-green-400 mb-2">🚀 Glow Up Plan</h3>
        <ul className="space-y-1 text-sm">
          {result.glow_up_plan?.map((item, i) => (
            <li key={i} className="text-slate-300">→ {item}</li>
          ))}
        </ul>
      </div>

      {/* Share Buttons */}
      <div className="flex gap-2 pt-4 border-t border-slate-700">
        <ShareButton platform="twitter" text={result.roast_lines?.[0]} />
        <ShareButton platform="linkedin" text={result.roast_lines?.[0]} />
        <ShareButton platform="whatsapp" text={result.roast_lines?.[0]} />
        <button className="flex-1 bg-red-600 hover:bg-red-700 px-4 py-2 rounded">
          Generate Card
        </button>
      </div>
    </div>
  );
};

// ============= components/RoastForm.tsx =============
export const RoastForm = ({ onSubmit, loading }) => {
  const [text, setText] = useState('');
  const [level, setLevel] = useState('medium');
  const [style, setStyle] = useState('all');

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit({ text, level, style });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {/* Text Input */}
      <div>
        <label className="block text-sm font-medium mb-2">
          What do you want roasted? 🔥
        </label>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Paste your resume, startup idea, LinkedIn post, or anything..."
          className="w-full h-40 p-4 bg-slate-700 text-white rounded border border-slate-600 focus:border-red-500"
          required
          minLength={10}
          maxLength={5000}
        />
        <p className="text-xs text-slate-400 mt-1">
          {text.length}/5000 characters
        </p>
      </div>

      {/* Roast Level */}
      <div>
        <label className="block text-sm font-medium mb-2">Roast Level</label>
        <div className="grid grid-cols-4 gap-2">
          {['light', 'medium', 'savage', 'unhinged'].map(lv => (
            <button
              key={lv}
              type="button"
              onClick={() => setLevel(lv)}
              className={`py-2 px-3 rounded capitalize ${
                level === lv
                  ? 'bg-red-600 text-white'
                  : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
              }`}
            >
              {lv === 'light' ? '😄' : lv === 'medium' ? '😬' : lv === 'savage' ? '💀' : '🤡'}
              <span className="ml-1">{lv}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Roast Style */}
      <div>
        <label className="block text-sm font-medium mb-2">Roast Style</label>
        <div className="grid grid-cols-3 gap-2">
          {['meme', 'investor', 'dev', 'desi', 'all'].map(st => (
            <button
              key={st}
              type="button"
              onClick={() => setStyle(st)}
              className={`py-2 px-3 rounded capitalize text-sm ${
                style === st
                  ? 'bg-red-600 text-white'
                  : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
              }`}
            >
              {st === 'meme' ? '🎭' : st === 'investor' ? '🦈' : st === 'dev' ? '👨‍💻' : st === 'desi' ? '🇮🇳' : '⭐'}
              <span className="ml-1">{st}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Submit */}
      <button
        type="submit"
        disabled={loading || text.length < 10}
        className="w-full bg-gradient-to-r from-red-600 to-red-700 hover:from-red-700 hover:to-red-800 text-white font-bold py-3 px-4 rounded disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
      >
        {loading ? (
          <>
            <span className="animate-spin">⚙️</span>
            Generating roast...
          </>
        ) : (
          <>
            <span>🔥</span>
            Let's Roast
          </>
        )}
      </button>
    </form>
  );
};

// ============= components/Leaderboard.tsx =============
export const Leaderboard = () => {
  const { leaderboard, loading } = useLeaderboard();

  if (loading) return <div className="text-center py-8">Loading leaderboard...</div>;

  return (
    <div className="bg-slate-900 rounded-lg overflow-hidden">
      <div className="bg-gradient-to-r from-red-600 to-red-700 p-4 text-white font-bold">
        🏆 Top Roasters This Week
      </div>
      <div className="divide-y divide-slate-700">
        {leaderboard.map((entry, i) => (
          <div key={entry.rank} className="p-4 flex items-center gap-4 hover:bg-slate-800">
            {/* Rank */}
            <div className="text-2xl font-bold text-red-500 w-8">
              {i === 0 ? '🥇' : i === 1 ? '🥈' : i === 2 ? '🥉' : entry.rank}
            </div>

            {/* User Info */}
            <div className="flex-1">
              <h3 className="font-bold">{entry.username}</h3>
              <p className="text-sm text-slate-400">
                {entry.total_roasts} roasts • Avg: {entry.avg_score.toFixed(1)}/10
              </p>
            </div>

            {/* Points */}
            <div className="text-right">
              <div className="font-bold text-lg">{entry.viral_points}</div>
              <div className="text-xs text-slate-400">viral pts</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

// ============= components/MetricBadge.tsx =============
const MetricBadge = ({ label, value }) => (
  <div className="bg-slate-700 p-2 rounded text-center">
    <div className="text-xs text-slate-400">{label}</div>
    <div className="text-lg font-bold text-red-400">
      {(value * 100).toFixed(0)}%
    </div>
  </div>
);

// ============= pages/Dashboard.tsx =============
export default function Dashboard() {
  const [result, setResult] = useState(null);
  const { roast, loading, error } = useRoast();

  const handleRoast = async (data) => {
    try {
      const result = await roast(data.text, {
        roastLevel: data.level,
        roastStyle: data.style,
      });
      setResult(result);
    } catch (err) {
      console.error('Roast failed:', err);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-black text-white">
      <div className="max-w-7xl mx-auto px-4 py-12">
        {/* Header */}
        <header className="text-center mb-12">
          <h1 className="text-5xl font-bold mb-2">
            🔥 Roast Engine
          </h1>
          <p className="text-xl text-slate-400">
            The most brutally honest feedback tool on the internet
          </p>
        </header>

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Form */}
          <div className="lg:col-span-1 lg:col-start-1">
            <div className="bg-slate-800 rounded-lg p-6">
              <RoastForm onSubmit={handleRoast} loading={loading} />
            </div>
          </div>

          {/* Results & Leaderboard */}
          <div className="lg:col-span-2 space-y-8">
            {result && <RoastCard result={result} />}
            {!result && !loading && (
              <div className="text-center py-12 text-slate-400">
                Submit something to get started
              </div>
            )}
            {loading && (
              <div className="text-center py-12">
                <div className="animate-spin text-4xl">⚙️</div>
                <p className="mt-4 text-slate-400">Generating your roast...</p>
              </div>
            )}
            {error && (
              <div className="bg-red-900 border border-red-700 p-4 rounded text-white">
                Error: {error}
              </div>
            )}
            <Leaderboard />
          </div>
        </div>

        {/* Footer */}
        <footer className="text-center mt-20 text-slate-500 border-t border-slate-700 pt-8">
          <p>Built with ❤️ to make feedback honest. Go viral. 🚀</p>
        </footer>
      </div>
    </div>
  );
}
