'use client';

import { useState } from 'react';

interface IdeaInputProps {
  /** Full novelty flow: clarify questions → search with novelty score */
  onSubmit: (idea: string) => void;
  /** Direct search: skip clarify, show companies in this space */
  onDirectSearch?: (idea: string) => void;
  isLoading?: boolean;
  /** Which action is in progress, for button labels */
  loadingMode?: 'novelty' | 'direct' | null;
}

export function IdeaInput({ onSubmit, onDirectSearch, isLoading = false, loadingMode = null }: IdeaInputProps) {
  const [idea, setIdea] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (idea.trim() && !isLoading) {
      onSubmit(idea.trim());
    }
  };

  const handleDirectSearch = () => {
    if (idea.trim() && !isLoading && onDirectSearch) {
      onDirectSearch(idea.trim());
    }
  };

  const examples = [
    'AI-powered resume screening tool',
    'Decentralized social media platform',
    'Carbon credit marketplace using blockchain',
    'AI tutoring app for language learning',
  ];

  return (
    <div className="w-full max-w-2xl mx-auto">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="idea" className="block text-sm font-medium text-gray-300 mb-2">
            Describe your idea
          </label>
          <textarea
            id="idea"
            value={idea}
            onChange={(e) => setIdea(e.target.value)}
            placeholder="Enter your idea, concept, or product description..."
            className="w-full h-32 px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
            disabled={isLoading}
          />
        </div>

        <div className="flex flex-col sm:flex-row gap-3">
          <button
            type="submit"
            disabled={!idea.trim() || isLoading}
            className="flex-1 py-3 px-6 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-colors flex items-center justify-center gap-2"
          >
            {isLoading && loadingMode === 'novelty' ? (
              <>
                <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                    fill="none"
                  />
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  />
                </svg>
                Analyzing...
              </>
            ) : (
              'Test Novelty Idea'
            )}
          </button>
          {onDirectSearch && (
            <button
              type="button"
              onClick={handleDirectSearch}
              disabled={!idea.trim() || isLoading}
              className="flex-1 py-3 px-6 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 disabled:cursor-not-allowed text-gray-200 font-semibold rounded-lg transition-colors flex items-center justify-center gap-2 border border-gray-600"
            >
              {isLoading && loadingMode === 'direct' ? (
                <>
                  <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                    <circle
                      className="opacity-25"
                      cx="12"
                      cy="12"
                      r="10"
                      stroke="currentColor"
                      strokeWidth="4"
                      fill="none"
                    />
                    <path
                      className="opacity-75"
                      fill="currentColor"
                      d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                    />
                  </svg>
                  Searching...
                </>
              ) : (
                'Direct Search'
              )}
            </button>
          )}
        </div>
        <p className="text-xs text-gray-500 text-center">
          <strong>Test Novelty Idea</strong> — answer a few questions, then get a novelty score and similar companies.
          {' '}
          <strong>Direct Search</strong> — skip questions and see companies in this space right away.
        </p>
      </form>

      <div className="mt-6">
        <p className="text-sm text-gray-500 mb-2">Try an example:</p>
        <div className="flex flex-wrap gap-2">
          {examples.map((example) => (
            <button
              key={example}
              onClick={() => setIdea(example)}
              className="px-3 py-1 text-sm bg-gray-800 hover:bg-gray-700 text-gray-400 rounded-full transition-colors"
              disabled={isLoading}
            >
              {example}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
