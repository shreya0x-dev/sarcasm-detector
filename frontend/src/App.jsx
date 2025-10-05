import React, { useState } from 'react';
import { Send, Sparkles, ThumbsUp, ThumbsDown, Loader2 } from 'lucide-react';

export default function SarcasmDetector() {
  const [text, setText] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  // Mock prediction function (replace with actual API call)
  const detectSarcasm = async () => {
    if (!text.trim()) return;
    
    setLoading(true);
    
    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 800));
    
    // Simple heuristic for demo (replace with actual ML model)
    const sarcasmIndicators = [
      'yeah right', 'sure', 'oh great', 'wonderful', 'perfect',
      'brilliant', 'fantastic', 'obviously', 'totally', 'real'
    ];
    
    const lowerText = text.toLowerCase();
    const hasIndicator = sarcasmIndicators.some(ind => lowerText.includes(ind));
    const hasExclamation = text.includes('!');
    const hasEllipsis = text.includes('...');
    
    const score = (hasIndicator ? 0.4 : 0) + 
                  (hasExclamation ? 0.2 : 0) + 
                  (hasEllipsis ? 0.2 : 0) +
                  (Math.random() * 0.3);
    
    const isSarcastic = score > 0.5;
    
    setResult({
      isSarcastic,
      confidence: Math.min(score, 0.95),
      explanation: isSarcastic 
        ? "Detected sarcastic tone with ironic language patterns"
        : "Text appears to be genuine and straightforward"
    });
    
    setLoading(false);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      detectSarcasm();
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-pink-50 to-blue-50 p-6 flex items-center justify-center">
      <div className="w-full max-w-2xl">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent mb-2">
            Sarcasm Detector
          </h1>
          <p className="text-gray-600">Because sometimes it's hard to tell... 🙄</p>
        </div>

        {/* Main Card */}
        <div className="bg-white rounded-3xl shadow-xl p-8 backdrop-blur-sm bg-opacity-95">
          {/* Input Area */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-3">
              Enter text to analyze
            </label>
            <textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type something... like 'Oh great, another meeting!' 🎭"
              className="w-full h-32 p-4 border-2 border-purple-200 rounded-2xl focus:border-purple-400 focus:outline-none resize-none text-gray-700 placeholder-gray-400 transition-colors"
            />
          </div>

          {/* Analyze Button */}
          <button
            onClick={detectSarcasm}
            disabled={!text.trim() || loading}
            className="w-full bg-gradient-to-r from-purple-500 to-pink-500 text-white font-semibold py-4 rounded-2xl hover:from-purple-600 hover:to-pink-600 disabled:from-gray-300 disabled:to-gray-400 disabled:cursor-not-allowed transition-all duration-300 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                Analyzing...
              </>
            ) : (
              <>
                <Send className="w-5 h-5" />
                Detect Sarcasm
              </>
            )}
          </button>

          {/* Results */}
          {result && (
            <div className="mt-8 animate-fadeIn">
              <div className={`p-6 rounded-2xl ${
                result.isSarcastic 
                  ? 'bg-gradient-to-br from-orange-50 to-red-50 border-2 border-orange-200' 
                  : 'bg-gradient-to-br from-green-50 to-emerald-50 border-2 border-green-200'
              }`}>
                {/* Result Header */}
                <div className="flex items-center gap-3 mb-4">
                  <div className={`w-12 h-12 rounded-full flex items-center justify-center ${
                    result.isSarcastic 
                      ? 'bg-orange-400' 
                      : 'bg-green-400'
                  }`}>
                    {result.isSarcastic 
                      ? <ThumbsDown className="w-6 h-6 text-white" />
                      : <ThumbsUp className="w-6 h-6 text-white" />
                    }
                  </div>
                  <div>
                    <h3 className="text-xl font-bold text-gray-800">
                      {result.isSarcastic ? '🙄 Sarcasm Detected!' : '😊 No Sarcasm'}
                    </h3>
                    <p className="text-sm text-gray-600">
                      Confidence: {(result.confidence * 100).toFixed(1)}%
                    </p>
                  </div>
                </div>

                {/* Confidence Bar */}
                <div className="mb-4">
                  <div className="w-full h-3 bg-gray-200 rounded-full overflow-hidden">
                    <div 
                      className={`h-full rounded-full transition-all duration-500 ${
                        result.isSarcastic 
                          ? 'bg-gradient-to-r from-orange-400 to-red-400' 
                          : 'bg-gradient-to-r from-green-400 to-emerald-400'
                      }`}
                      style={{ width: `${result.confidence * 100}%` }}
                    />
                  </div>
                </div>

                {/* Explanation */}
                <p className="text-gray-700 text-sm">
                  {result.explanation}
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="text-center mt-6 text-sm text-gray-500">
          Powered by machine learning & a touch of magic ✨
        </div>
      </div>

      <style jsx>{`
        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(-10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
        .animate-fadeIn {
          animation: fadeIn 0.5s ease-out;
        }
      `}</style>
    </div>
  );
}