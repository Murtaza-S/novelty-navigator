'use client';

import { useState } from 'react';
import { IdeaInput, ClarifyQuestions, NoveltyMeter, ResultsCard, MintButton } from '@/components';
import { api, type ClarifyingQuestion, type SearchResult } from '@/lib/api';

type Step = 'input' | 'clarify' | 'results';

export default function Home() {
  const [step, setStep] = useState<Step>('input');
  const [idea, setIdea] = useState('');
  const [questions, setQuestions] = useState<ClarifyingQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [results, setResults] = useState<SearchResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [loadingMode, setLoadingMode] = useState<'novelty' | 'direct' | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleIdeaSubmit = async (submittedIdea: string) => {
    setIdea(submittedIdea);
    setIsLoading(true);
    setLoadingMode('novelty');
    setError(null);

    try {
      const response = await api.clarify(submittedIdea);
      setQuestions(response.questions);
      setStep('clarify');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to process idea');
    } finally {
      setIsLoading(false);
      setLoadingMode(null);
    }
  };

  const handleClarifySubmit = async (submittedAnswers: Record<string, string>) => {
    setAnswers(submittedAnswers);
    setIsLoading(true);
    setError(null);

    try {
      const response = await api.search(idea, submittedAnswers);
      setResults(response);
      setStep('results');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Search failed');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDirectSearch = async (searchIdea: string) => {
    setIdea(searchIdea);
    setIsLoading(true);
    setLoadingMode('direct');
    setError(null);

    try {
      const response = await api.search(searchIdea, {});
      setResults(response);
      setStep('results');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Search failed');
    } finally {
      setIsLoading(false);
      setLoadingMode(null);
    }
  };

  const handleReset = () => {
    setStep('input');
    setIdea('');
    setQuestions([]);
    setAnswers({});
    setResults(null);
    setError(null);
  };

  const generateResultsHash = () => {
    if (!results) return '';
    return btoa(JSON.stringify({ id: results.id, score: results.novelty_score })).substring(0, 32);
  };

  return (
    <div className="min-h-screen bg-gray-900">
      {/* Header */}
      <header className="border-b border-gray-800">
        <div className="max-w-5xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
              <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
              </svg>
            </div>
            <h1 className="text-xl font-bold text-white">Novelty Navigator</h1>
          </div>
          {step !== 'input' && (
            <button
              onClick={handleReset}
              className="text-sm text-gray-400 hover:text-white transition-colors"
            >
              Start Over
            </button>
          )}
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-5xl mx-auto px-4 py-12">
        {/* Hero - only on input step */}
        {step === 'input' && (
          <div className="text-center mb-12">
            <h2 className="text-4xl font-bold text-white mb-4">
              Is Your Idea <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-purple-500">Novel</span>?
            </h2>
            <p className="text-gray-400 text-lg max-w-2xl mx-auto">
              Discover if your idea is unique. Find similar companies, calculate novelty score,
              and mint proof of originality on the blockchain.
            </p>
          </div>
        )}

        {/* Progress Steps */}
        {step !== 'input' && (
          <div className="flex items-center justify-center gap-4 mb-12">
            {['Input', 'Clarify', 'Results'].map((label, index) => {
              const stepNames: Step[] = ['input', 'clarify', 'results'];
              const isActive = stepNames.indexOf(step) >= index;
              const isCurrent = stepNames[index] === step;

              return (
                <div key={label} className="flex items-center gap-4">
                  <div className="flex items-center gap-2">
                    <div
                      className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium transition-colors ${
                        isActive
                          ? 'bg-blue-600 text-white'
                          : 'bg-gray-800 text-gray-500'
                      } ${isCurrent ? 'ring-2 ring-blue-400 ring-offset-2 ring-offset-gray-900' : ''}`}
                    >
                      {index + 1}
                    </div>
                    <span className={`text-sm ${isActive ? 'text-white' : 'text-gray-500'}`}>
                      {label}
                    </span>
                  </div>
                  {index < 2 && (
                    <div className={`w-12 h-0.5 ${isActive ? 'bg-blue-600' : 'bg-gray-800'}`} />
                  )}
                </div>
              );
            })}
          </div>
        )}

        {/* Error Display */}
        {error && (
          <div className="max-w-2xl mx-auto mb-8 p-4 bg-red-900/30 border border-red-800 rounded-lg text-red-400">
            {error}
          </div>
        )}

        {/* Step Content */}
        {step === 'input' && (
          <IdeaInput
            onSubmit={handleIdeaSubmit}
            onDirectSearch={handleDirectSearch}
            isLoading={isLoading}
            loadingMode={loadingMode}
          />
        )}

        {step === 'clarify' && (
          <ClarifyQuestions
            questions={questions}
            onSubmit={handleClarifySubmit}
            onBack={() => setStep('input')}
            isLoading={isLoading}
          />
        )}

        {step === 'results' && results && (
          <div className="space-y-8">
            {/* Two Column Layout */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
              {/* Left Column - Novelty Score & Mint */}
              <div className="space-y-6">
                <NoveltyMeter score={results.novelty_score} threshold={70} />

                {results.is_novel && (
                  <MintButton
                    idea={results.refined_idea}
                    noveltyScore={results.novelty_score}
                    searchResultsHash={generateResultsHash()}
                  />
                )}
              </div>

              {/* Right Column - Results */}
              <div className="lg:col-span-2">
                <ResultsCard
                  companies={results.companies}
                  concepts={results.related_concepts}
                  analysisSummary={results.analysis_summary}
                  refinedIdea={results.refined_idea}
                />
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-800 mt-auto">
        <div className="max-w-5xl mx-auto px-4 py-6 text-center text-sm text-gray-500">
          Built for Scoop AI Hackathon Tokyo 2026 • Neo × SpoonOS × IFSTAGE
        </div>
      </footer>
    </div>
  );
}
