'use client';

import { useState } from 'react';
import { api } from '@/lib/api';

interface MintButtonProps {
  idea: string;
  noveltyScore: number;
  searchResultsHash: string;
  disabled?: boolean;
}

export function MintButton({
  idea,
  noveltyScore,
  searchResultsHash,
  disabled = false,
}: MintButtonProps) {
  const [status, setStatus] = useState<'idle' | 'connecting' | 'minting' | 'success' | 'error'>('idle');
  const [walletAddress, setWalletAddress] = useState<string>('');
  const [txHash, setTxHash] = useState<string>('');
  const [explorerUrl, setExplorerUrl] = useState<string>('');
  const [error, setError] = useState<string>('');

  const connectWallet = async () => {
    setStatus('connecting');

    // Check for NeoLine wallet
    if (typeof window !== 'undefined' && (window as unknown as { NEOLine?: unknown }).NEOLine) {
      try {
        // Mock wallet connection for demo
        // In production, use: const neoline = new (window as any).NEOLine.Init();
        setWalletAddress('NXV7ZhHiyM1aHXwpVsRZC6BwNFP2jghXAq'); // Demo address
        setStatus('idle');
      } catch {
        setError('Failed to connect wallet');
        setStatus('error');
      }
    } else {
      // Demo mode without wallet
      setWalletAddress('DEMO_WALLET_' + Math.random().toString(36).substring(7));
      setStatus('idle');
    }
  };

  const mint = async () => {
    if (!walletAddress) {
      await connectWallet();
      return;
    }

    setStatus('minting');
    setError('');

    try {
      const result = await api.mint(idea, noveltyScore, searchResultsHash, walletAddress);

      if (result.success) {
        setTxHash(result.transaction_hash || '');
        setExplorerUrl(result.explorer_url || '');
        setStatus('success');
      } else {
        setError(result.error || 'Minting failed');
        setStatus('error');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Minting failed');
      setStatus('error');
    }
  };

  if (status === 'success') {
    return (
      <div className="bg-green-900/30 border border-green-800 rounded-lg p-6">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-10 h-10 bg-green-500 rounded-full flex items-center justify-center">
            <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <div>
            <h3 className="text-lg font-semibold text-green-400">NFT Minted Successfully!</h3>
            <p className="text-sm text-gray-400">Your proof of idea is now on the blockchain</p>
          </div>
        </div>

        {txHash && (
          <div className="space-y-2 text-sm">
            <div>
              <span className="text-gray-500">Transaction: </span>
              <code className="text-gray-300">{txHash.substring(0, 20)}...</code>
            </div>
            {explorerUrl && (
              <a
                href={explorerUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-block text-blue-400 hover:text-blue-300"
              >
                View on Neo Explorer →
              </a>
            )}
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
      <div className="flex items-center gap-3 mb-4">
        <div className="w-10 h-10 bg-gradient-to-br from-purple-500 to-blue-500 rounded-full flex items-center justify-center">
          <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
        </div>
        <div>
          <h3 className="text-lg font-semibold text-white">Mint Proof of Idea</h3>
          <p className="text-sm text-gray-400">Timestamp your novel idea on Neo blockchain</p>
        </div>
      </div>

      {walletAddress && (
        <div className="mb-4 p-3 bg-gray-900 rounded-lg">
          <span className="text-xs text-gray-500">Connected Wallet:</span>
          <p className="text-sm text-gray-300 font-mono truncate">{walletAddress}</p>
        </div>
      )}

      {error && (
        <div className="mb-4 p-3 bg-red-900/30 border border-red-800 rounded-lg text-red-400 text-sm">
          {error}
        </div>
      )}

      <button
        onClick={mint}
        disabled={disabled || status === 'minting' || status === 'connecting'}
        className="w-full py-3 px-6 bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 disabled:from-gray-700 disabled:to-gray-700 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-all flex items-center justify-center gap-2"
      >
        {status === 'connecting' && (
          <>
            <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
            </svg>
            Connecting Wallet...
          </>
        )}
        {status === 'minting' && (
          <>
            <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
            </svg>
            Minting NFT...
          </>
        )}
        {(status === 'idle' || status === 'error') && (
          <>
            {!walletAddress ? 'Connect Wallet & Mint' : 'Mint Proof of Idea NFT'}
          </>
        )}
      </button>

      <p className="mt-3 text-xs text-gray-500 text-center">
        Minting on Neo Testnet • No real funds required
      </p>
    </div>
  );
}
