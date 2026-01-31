'use client';

import type { CompanyMatch, RelatedConcept } from '@/lib/api';

interface ResultsCardProps {
  companies: CompanyMatch[];
  concepts: RelatedConcept[];
  analysisSummary: string;
  refinedIdea: string;
}

export function ResultsCard({
  companies,
  concepts,
  analysisSummary,
  refinedIdea,
}: ResultsCardProps) {
  const getSimilarityColor = (score: number) => {
    if (score >= 80) return 'text-red-400 bg-red-900/30';
    if (score >= 60) return 'text-orange-400 bg-orange-900/30';
    if (score >= 40) return 'text-yellow-400 bg-yellow-900/30';
    return 'text-green-400 bg-green-900/30';
  };

  return (
    <div className="space-y-6">
      {/* Refined Idea */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <h3 className="text-lg font-semibold text-white mb-2">Your Idea (Refined)</h3>
        <p className="text-gray-300">{refinedIdea}</p>
      </div>

      {/* Analysis Summary */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <h3 className="text-lg font-semibold text-white mb-2">Market Analysis</h3>
        <p className="text-gray-400">{analysisSummary}</p>
      </div>

      {/* Similar Companies */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <h3 className="text-lg font-semibold text-white mb-4">
          Similar Companies & Products ({companies.length})
        </h3>

        {companies.length === 0 ? (
          <p className="text-gray-500 italic">No similar companies found - this is a good sign!</p>
        ) : (
          <div className="space-y-4">
            {companies.map((company, index) => (
              <div
                key={index}
                className="flex items-start gap-4 p-4 bg-gray-900 rounded-lg"
              >
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <h4 className="font-medium text-white">{company.name}</h4>
                    {company.category && (
                      <span className="px-2 py-0.5 text-xs bg-gray-700 text-gray-400 rounded">
                        {company.category}
                      </span>
                    )}
                  </div>
                  <p className="text-sm text-gray-400 mb-2">{company.description}</p>
                  {company.url && (
                    <a
                      href={company.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-sm text-blue-400 hover:text-blue-300"
                    >
                      Visit website →
                    </a>
                  )}
                </div>
                <div
                  className={`px-3 py-1 rounded-full text-sm font-medium ${getSimilarityColor(
                    company.similarity_score
                  )}`}
                >
                  {Math.round(company.similarity_score)}% similar
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Related Concepts */}
      {concepts.length > 0 && (
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <h3 className="text-lg font-semibold text-white mb-4">Related Technologies & Concepts</h3>
          <div className="flex flex-wrap gap-2">
            {concepts.map((concept, index) => (
              <div
                key={index}
                className="group relative px-3 py-2 bg-gray-700 hover:bg-gray-600 rounded-lg cursor-help transition-colors"
              >
                <span className="text-gray-300">{concept.name}</span>
                <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-3 py-2 bg-gray-900 text-sm text-gray-300 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-10">
                  {concept.relevance}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
