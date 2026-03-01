'use client';

import React, { useState } from 'react';

type SearchResult = {
  title?: string;
  file?: string;
  content?: string;
  score?: number;
};

export default function KnowledgeSearch() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim() || isLoading) return;

    setIsLoading(true);
    setError(null);
    setHasSearched(true);

    try {
      const response = await fetch(
        `http://localhost:8000/api/knowledge?query=${encodeURIComponent(query.trim())}`
      );

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setResults(data.results || []);
    } catch (err: any) {
      console.error('Search error:', err);
      setError(err.message || 'An error occurred while searching.');
      setResults([]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col min-h-[calc(100vh-4rem)] max-w-5xl mx-auto text-gray-100">
      <div className="mb-8 text-center">
        <h1 className="text-3xl font-bold text-white mb-4">Knowledge Base</h1>
        <form onSubmit={handleSearch} className="max-w-2xl mx-auto relative">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            disabled={isLoading}
            placeholder="Search the knowledge base..."
            className="w-full bg-[#1a1a2e] border border-gray-700 text-white rounded-xl px-6 py-4 text-lg focus:outline-none focus:ring-2 focus:ring-blue-500 shadow-lg disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={isLoading || !query.trim()}
            className="absolute right-2 top-2 bottom-2 bg-blue-600 hover:bg-blue-700 text-white px-6 rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? 'Searching...' : 'Search'}
          </button>
        </form>
      </div>

      <div className="flex-1">
        {isLoading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
          </div>
        ) : error ? (
          <div className="bg-red-900/50 border border-red-800 text-red-200 px-6 py-4 rounded-xl text-center">
            {error}
          </div>
        ) : hasSearched && results.length === 0 ? (
          <div className="text-center text-gray-400 py-12 bg-[#1a1a2e] rounded-xl border border-gray-800">
            <p className="text-xl">No results found for "{query}"</p>
            <p className="mt-2 text-sm">Try adjusting your search terms</p>
          </div>
        ) : (
          <div className="grid gap-6">
            {results.map((result, index) => (
              <div
                key={result.file ? `${result.file}-${index}` : index}
                className="bg-[#1a1a2e] border border-gray-800 rounded-xl p-6 hover:border-gray-600 transition-colors shadow-lg"
              >
                <div className="flex justify-between items-start mb-3">
                  <h3 className="text-xl font-semibold text-blue-400 break-all">
                    {result.title || result.file || 'Untitled Document'}
                  </h3>
                  {result.score !== undefined && (
                    <span className="bg-gray-800 text-gray-300 text-xs px-2 py-1 rounded-md ml-4 whitespace-nowrap">
                      Score: {result.score.toFixed(2)}
                    </span>
                  )}
                </div>
                {result.file && result.title && (
                  <div className="text-xs text-gray-500 mb-3 font-mono break-all">
                    {result.file}
                  </div>
                )}
                {result.content && (
                  <p className="text-gray-300 text-sm leading-relaxed">
                    {result.content.length > 300
                      ? `${result.content.substring(0, 300)}...`
                      : result.content}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
