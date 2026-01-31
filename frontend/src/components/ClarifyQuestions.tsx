'use client';

import { useState } from 'react';
import type { ClarifyingQuestion } from '@/lib/api';

interface ClarifyQuestionsProps {
  questions: ClarifyingQuestion[];
  onSubmit: (answers: Record<string, string>) => void;
  onBack: () => void;
  isLoading?: boolean;
}

export function ClarifyQuestions({
  questions,
  onSubmit,
  onBack,
  isLoading = false,
}: ClarifyQuestionsProps) {
  const [answers, setAnswers] = useState<Record<string, string>>({});

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(answers);
  };

  const updateAnswer = (questionId: string, value: string) => {
    setAnswers((prev) => ({ ...prev, [questionId]: value }));
  };

  const allAnswered = questions.every((q) => answers[q.id]?.trim());

  return (
    <div className="w-full max-w-2xl mx-auto">
      <div className="mb-6">
        <button
          onClick={onBack}
          className="text-gray-400 hover:text-white flex items-center gap-1 text-sm"
          disabled={isLoading}
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
          </svg>
          Back to idea
        </button>
      </div>

      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <h2 className="text-xl font-semibold text-white mb-2">Help us understand your idea better</h2>
        <p className="text-gray-400 text-sm mb-6">
          Answer these questions to get more accurate results
        </p>

        <form onSubmit={handleSubmit} className="space-y-6">
          {questions.map((question, index) => (
            <div key={question.id} className="space-y-2">
              <label className="block text-sm font-medium text-gray-300">
                {index + 1}. {question.question}
              </label>

              {question.type === 'select' && question.options ? (
                <div className="flex flex-wrap gap-2">
                  {question.options.map((option) => (
                    <button
                      key={option}
                      type="button"
                      onClick={() => updateAnswer(question.id, option)}
                      className={`px-4 py-2 rounded-lg text-sm transition-colors ${
                        answers[question.id] === option
                          ? 'bg-blue-600 text-white'
                          : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                      }`}
                      disabled={isLoading}
                    >
                      {option}
                    </button>
                  ))}
                </div>
              ) : (
                <input
                  type="text"
                  value={answers[question.id] || ''}
                  onChange={(e) => updateAnswer(question.id, e.target.value)}
                  placeholder="Your answer..."
                  className="w-full px-4 py-2 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  disabled={isLoading}
                />
              )}
            </div>
          ))}

          <button
            type="submit"
            disabled={!allAnswered || isLoading}
            className="w-full py-3 px-6 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-colors flex items-center justify-center gap-2"
          >
            {isLoading ? (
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
              'Search for Similar Ideas'
            )}
          </button>
        </form>
      </div>
    </div>
  );
}
