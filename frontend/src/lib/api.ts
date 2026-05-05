/**
 * API client for Novelty Navigator backend
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/** Parse backend error body (e.g. 503 readiness: message, services) into a single message. */
async function parseErrorResponse(response: Response): Promise<string> {
  const text = await response.text();
  try {
    const body = JSON.parse(text);
    const detail = body.detail;
    if (detail && typeof detail === 'object' && typeof detail.message === 'string') {
      return detail.message;
    }
    if (detail && typeof detail === 'string') return detail;
  } catch {
    // ignore
  }
  return text || response.statusText || `Request failed (${response.status})`;
}

export interface ClarifyingQuestion {
  id: string;
  question: string;
  options?: string[];
  type: 'text' | 'select' | 'multiselect';
}

export interface ClarifyResponse {
  questions: ClarifyingQuestion[];
  refined_idea?: string;
}

export interface CompanyMatch {
  name: string;
  description: string;
  url?: string;
  similarity_score: number;
  category?: string;
}

export interface RelatedConcept {
  name: string;
  relevance: string;
}

export interface SearchResult {
  id: string;
  original_idea: string;
  refined_idea: string;
  companies: CompanyMatch[];
  related_concepts: RelatedConcept[];
  novelty_score: number;
  is_novel: boolean;
  analysis_summary: string;
  searched_at: string;
}

export interface MintResponse {
  success: boolean;
  transaction_hash?: string;
  nft_id?: string;
  explorer_url?: string;
  error?: string;
}

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE) {
    this.baseUrl = baseUrl;
  }

  async clarify(idea: string, answers?: Record<string, string>): Promise<ClarifyResponse> {
    const response = await fetch(`${this.baseUrl}/api/clarify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ idea, answers }),
    });

    if (!response.ok) {
      const err = await parseErrorResponse(response);
      throw new Error(err);
    }

    return response.json();
  }

  async search(idea: string, clarifications: Record<string, string>): Promise<SearchResult> {
    const response = await fetch(`${this.baseUrl}/api/search`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ idea, clarifications }),
    });

    if (!response.ok) {
      const err = await parseErrorResponse(response);
      throw new Error(err);
    }

    return response.json();
  }

  async getResult(id: string): Promise<SearchResult> {
    const response = await fetch(`${this.baseUrl}/api/results/${id}`);

    if (!response.ok) {
      throw new Error(`Get result failed: ${response.statusText}`);
    }

    return response.json();
  }

  async mint(
    idea: string,
    noveltyScore: number,
    searchResultsHash: string,
    walletAddress: string
  ): Promise<MintResponse> {
    const response = await fetch(`${this.baseUrl}/api/mint`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        idea,
        novelty_score: noveltyScore,
        search_results_hash: searchResultsHash,
        wallet_address: walletAddress,
      }),
    });

    if (!response.ok) {
      throw new Error(`Mint failed: ${response.statusText}`);
    }

    return response.json();
  }
}

export const api = new ApiClient();
