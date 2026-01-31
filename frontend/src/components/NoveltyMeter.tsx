'use client';

interface NoveltyMeterProps {
  score: number;
  threshold?: number;
}

export function NoveltyMeter({ score, threshold = 70 }: NoveltyMeterProps) {
  const isNovel = score >= threshold;

  // Determine color based on score
  const getColor = () => {
    if (score >= 80) return 'text-green-400';
    if (score >= 70) return 'text-green-500';
    if (score >= 50) return 'text-yellow-500';
    if (score >= 30) return 'text-orange-500';
    return 'text-red-500';
  };

  const getGradient = () => {
    if (score >= 80) return 'from-green-500 to-green-400';
    if (score >= 70) return 'from-green-600 to-green-500';
    if (score >= 50) return 'from-yellow-600 to-yellow-500';
    if (score >= 30) return 'from-orange-600 to-orange-500';
    return 'from-red-600 to-red-500';
  };

  const getMessage = () => {
    if (score >= 90) return 'Highly Novel! Very unique idea.';
    if (score >= 80) return 'Novel! Few similar solutions exist.';
    if (score >= 70) return 'Fairly Novel. Some competition exists.';
    if (score >= 50) return 'Moderate novelty. Several competitors.';
    if (score >= 30) return 'Low novelty. Many similar solutions.';
    return 'Very common idea. Saturated market.';
  };

  return (
    <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-white">Novelty Score</h3>
        {isNovel && (
          <span className="px-3 py-1 bg-green-900/50 text-green-400 text-sm font-medium rounded-full border border-green-800">
            Eligible for NFT
          </span>
        )}
      </div>

      {/* Score display */}
      <div className="flex items-baseline gap-2 mb-4">
        <span className={`text-5xl font-bold ${getColor()}`}>{Math.round(score)}</span>
        <span className="text-2xl text-gray-500">/ 100</span>
      </div>

      {/* Progress bar */}
      <div className="relative h-4 bg-gray-700 rounded-full overflow-hidden mb-3">
        <div
          className={`absolute left-0 top-0 h-full bg-gradient-to-r ${getGradient()} transition-all duration-1000 ease-out`}
          style={{ width: `${score}%` }}
        />
        {/* Threshold marker */}
        <div
          className="absolute top-0 h-full w-0.5 bg-white/50"
          style={{ left: `${threshold}%` }}
        />
      </div>

      {/* Threshold label */}
      <div className="flex justify-between text-xs text-gray-500 mb-4">
        <span>Common</span>
        <span style={{ marginLeft: `${threshold - 15}%` }}>Threshold ({threshold}%)</span>
        <span>Unique</span>
      </div>

      {/* Message */}
      <p className="text-gray-400 text-sm">{getMessage()}</p>
    </div>
  );
}
