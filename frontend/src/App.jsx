import React, { useState } from 'react';
import axios from 'axios';

function App() {
  const [text, setText] = useState('');
  const [roastLevel, setRoastLevel] = useState('medium');
  const [roastStyle, setRoastStyle] = useState('all');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const roastLevels = [
    { value: 'light', label: '😄 Light', color: 'bg-green-500' },
    { value: 'medium', label: '😬 Medium', color: 'bg-yellow-500' },
    { value: 'savage', label: '💀 Savage', color: 'bg-red-500' },
    { value: 'unhinged', label: '🤡 Unhinged', color: 'bg-purple-500' }
  ];

  const handleRoast = async () => {
    if (!text.trim() || text.length < 10) {
      setError('Please enter at least 10 characters to roast');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await axios.post('http://localhost:8000/roast', {
        text: text,
        roast_level: roastLevel,
        roast_style: roastStyle
      });

      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Roast failed. Try again!');
    } finally {
      setLoading(false);
    }
  };

  const handleShare = async () => {
    if (!result) return;

    try {
      const response = await axios.post('http://localhost:8000/share-card', {
        roast_response: result
      });
      const b64 = response.data?.image_base64;
      if (b64) {
        const link = document.createElement('a');
        link.href = `data:image/png;base64,${b64}`;
        link.download = 'roast-card.png';
        link.click();
      }
      if (response.data?.share_text && navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(response.data.share_text);
      }
    } catch (err) {
      alert('Share failed. Try again!');
    }
  };

  const getScoreColor = (score) => {
    if (score >= 7) return 'text-green-600';
    if (score >= 5) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreEmoji = (score) => {
    if (score >= 7) return '🔥';
    if (score >= 5) return '😐';
    return '💀';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-6xl font-bold text-white mb-4">
            🔥 Roast Engine
          </h1>
          <p className="text-xl text-gray-300 mb-2">
            The most brutally honest feedback tool on the internet
          </p>
          <p className="text-sm text-gray-400">
            Get brutally honest feedback in 10 seconds
          </p>
        </div>

        {/* Main Content */}
        <div className="max-w-4xl mx-auto">
          {/* Input Section */}
          <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 mb-8">
            <h2 className="text-2xl font-bold text-white mb-6">
              What do you want roasted today?
            </h2>

            {/* Content Type Buttons */}
            <div className="flex gap-4 mb-6">
              {['Resume', 'Startup Idea', 'LinkedIn'].map((type) => (
                <button
                  key={type}
                  className="px-6 py-3 bg-white/20 hover:bg-white/30 text-white rounded-lg transition-all"
                >
                  {type}
                </button>
              ))}
            </div>

            {/* Text Input */}
            <textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Paste your resume, startup idea, or LinkedIn bio here..."
              className="w-full h-48 p-4 bg-white/10 border border-white/20 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:border-white/40 resize-none"
            />

            {/* Roast Level Selector */}
            <div className="mt-6">
              <label className="text-white font-semibold mb-3 block">
                Roast Level:
              </label>
              <div className="flex gap-3 flex-wrap">
                {roastLevels.map((level) => (
                  <button
                    key={level.value}
                    onClick={() => setRoastLevel(level.value)}
                    className={`px-4 py-2 rounded-lg font-medium transition-all ${
                      roastLevel === level.value
                        ? `${level.color} text-white` 
                        : 'bg-white/20 text-white hover:bg-white/30'
                    }`}
                  >
                    {level.label}
                  </button>
                ))}
              </div>
            </div>

            <div className="mt-6">
              <label className="text-white font-semibold mb-3 block">
                Roast persona:
              </label>
              <div className="flex gap-3 flex-wrap">
                {[
                  { value: 'all', label: '🔀 All personas' },
                  { value: 'meme', label: '😂 Meme only' },
                  { value: 'investor', label: '🦈 Investor only' },
                  { value: 'dev', label: '💻 Dev only' },
                  { value: 'desi', label: '🇮🇳 Desi only' }
                ].map((s) => (
                  <button
                    key={s.value}
                    type="button"
                    onClick={() => setRoastStyle(s.value)}
                    className={`px-4 py-2 rounded-lg font-medium transition-all ${
                      roastStyle === s.value
                        ? 'bg-indigo-600 text-white'
                        : 'bg-white/20 text-white hover:bg-white/30'
                    }`}
                  >
                    {s.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Error Message */}
            {error && (
              <div className="mt-4 p-3 bg-red-500/20 border border-red-500/50 rounded-lg text-red-200">
                {error}
              </div>
            )}

            {/* Roast Button */}
            <button
              onClick={handleRoast}
              disabled={loading}
              className="mt-6 w-full py-4 bg-gradient-to-r from-red-600 to-orange-600 hover:from-red-700 hover:to-orange-700 disabled:from-gray-600 disabled:to-gray-700 text-white font-bold rounded-lg transition-all transform hover:scale-105 disabled:scale-100"
            >
              {loading ? '🔥 Roasting...' : '🔥 ROAST IT'}
            </button>
          </div>

          {/* Results Section */}
          {result && (
            <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8">
              {/* Score Header */}
              <div className="text-center mb-8">
                <div className={`text-6xl font-bold ${getScoreColor(result.score)} mb-2`}>
                  {getScoreEmoji(result.score)} {result.score}/10
                </div>
                <p className="text-white text-lg">
                  {result.score >= 7 ? 'Actually decent!' : 
                   result.score >= 5 ? 'Meh, could be worse' : 
                   'Ouch. That hurts.'}
                </p>
              </div>

              {/* Roast Lines */}
              <div className="mb-8">
                <h3 className="text-2xl font-bold text-white mb-4">🔥 The Roast</h3>
                <div className="space-y-3">
                  {result.roast_lines.map((line, index) => (
                    <div
                      key={index}
                      className="p-4 bg-white/10 border-l-4 border-red-500 rounded-lg"
                    >
                      <p className="text-white text-lg">"{line}"</p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Reality Check */}
              <div className="mb-8">
                <h3 className="text-2xl font-bold text-white mb-4">🧠 Reality Check</h3>
                <ul className="space-y-2">
                  {result.reality_check.map((point, index) => (
                    <li key={index} className="flex items-start text-gray-300">
                      <span className="text-red-400 mr-2">•</span>
                      {point}
                    </li>
                  ))}
                </ul>
              </div>

              {/* Glow Up Plan */}
              <div className="mb-8">
                <h3 className="text-2xl font-bold text-white mb-4">🚀 Glow-Up Plan</h3>
                <ul className="space-y-2">
                  {result.glow_up_plan.map((fix, index) => (
                    <li key={index} className="flex items-start text-gray-300">
                      <span className="text-green-400 mr-2">→</span>
                      {fix}
                    </li>
                  ))}
                </ul>
              </div>

              {/* Share Button */}
              <div className="text-center">
                <button
                  onClick={handleShare}
                  className="px-8 py-3 bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white font-bold rounded-lg transition-all transform hover:scale-105"
                >
                  📱 Share Your Roast Card
                </button>
                <p className="text-gray-400 text-sm mt-2">
                  Viral potential: {result.viral_rating > 0.7 ? '🔥 HIGH' : '😐 MEDIUM'}
                  {' · '}Downloads a PNG and copies caption to clipboard
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="text-center mt-16 text-gray-400">
          <p>Built with multi-agent AI system • Not a ChatGPT wrapper</p>
          <p className="text-sm mt-2">Processing time: {result?.processing_time?.toFixed(2)}s</p>
        </div>
      </div>
    </div>
  );
}

export default App;
