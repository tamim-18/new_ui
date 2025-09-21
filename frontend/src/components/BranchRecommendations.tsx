'use client';

import { useState, useEffect } from 'react';

interface BranchRecommendationsProps {
  userId: string;
}

interface BranchData {
  branch_id: number;
  branch_title: string;
  recommendation_score: number;
  score_breakdown: {
    cuisine_match?: number;
    rating?: number;
    popularity?: number;
    novelty?: number;
  };
  is_visited: boolean;
}

export default function BranchRecommendations({ userId }: BranchRecommendationsProps) {
  const [data, setData] = useState<BranchData[]>([]);
  const [loading, setLoading] = useState(true);
  const [sortBy, setSortBy] = useState<'score' | 'visited' | 'branch'>('score');
  const [filterBy, setFilterBy] = useState<'all' | 'visited' | 'not_visited'>('all');

  useEffect(() => {
    fetchBranchRecommendations();
  }, [userId]);

  const fetchBranchRecommendations = async () => {
    try {
      setLoading(true);
      const response = await fetch(`http://localhost:8000/api/recommendations/user/${userId}/branch-scores?limit=20`);
      if (response.ok) {
        const result = await response.json();
        setData(result.top_recommendations || []);
      }
    } catch (error) {
      console.error('Error fetching branch recommendations:', error);
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score: number) => {
    if (score > 0.8) return 'text-green-700 bg-green-100 border-green-300';
    if (score > 0.6) return 'text-yellow-700 bg-yellow-100 border-yellow-300';
    if (score > 0.4) return 'text-orange-700 bg-orange-100 border-orange-300';
    return 'text-red-700 bg-red-100 border-red-300';
  };

  const getScoreGradient = (score: number) => {
    if (score > 0.8) return 'from-green-400 to-green-600';
    if (score > 0.6) return 'from-yellow-400 to-yellow-600';
    if (score > 0.4) return 'from-orange-400 to-orange-600';
    return 'from-red-400 to-red-600';
  };

  const filteredData = data.filter(branch => {
    if (filterBy === 'visited') return branch.is_visited;
    if (filterBy === 'not_visited') return !branch.is_visited;
    return true;
  });

  const sortedData = [...filteredData].sort((a, b) => {
    switch (sortBy) {
      case 'score':
        return b.recommendation_score - a.recommendation_score;
      case 'visited':
        return Number(b.is_visited) - Number(a.is_visited);
      case 'branch':
        return a.branch_id - b.branch_id;
      default:
        return 0;
    }
  });

  if (loading) {
    return (
      <div className="bg-gradient-to-br from-white to-gray-50 rounded-2xl shadow-xl border border-gray-200 p-8">
        <div className="flex items-center mb-8">
          <div className="w-12 h-12 bg-gradient-to-r from-purple-500 to-pink-600 rounded-xl flex items-center justify-center mr-4 animate-pulse">
            <span className="text-2xl">🏪</span>
          </div>
          <div>
            <h2 className="text-2xl font-bold text-gray-800">Branch Recommendations</h2>
            <p className="text-gray-600">Loading recommendation scores...</p>
          </div>
        </div>
        <div className="animate-pulse space-y-4">
          <div className="h-4 bg-gray-200 rounded w-3/4"></div>
          <div className="h-4 bg-gray-200 rounded w-1/2"></div>
          <div className="h-4 bg-gray-200 rounded w-2/3"></div>
        </div>
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="bg-gradient-to-br from-white to-gray-50 rounded-2xl shadow-xl border border-gray-200 p-8">
        <div className="flex items-center mb-8">
          <div className="w-12 h-12 bg-gradient-to-r from-purple-500 to-pink-600 rounded-xl flex items-center justify-center mr-4">
            <span className="text-2xl">🏪</span>
          </div>
          <div>
            <h2 className="text-2xl font-bold text-gray-800">Branch Recommendations</h2>
            <p className="text-gray-600">No branch recommendation data available</p>
          </div>
        </div>
        <div className="text-center py-16">
          <div className="w-24 h-24 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-6">
            <span className="text-4xl">🏪</span>
          </div>
          <h3 className="text-xl font-semibold text-gray-700 mb-2">No Branch Recommendation Data Available</h3>
          <p className="text-gray-500">This user has no branch recommendation data</p>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-gradient-to-br from-white to-gray-50 rounded-2xl shadow-xl border border-gray-200 p-8">
      {/* Header */}
      <div className="flex items-center mb-8">
        <div className="w-12 h-12 bg-gradient-to-r from-purple-500 to-pink-600 rounded-xl flex items-center justify-center mr-4">
          <span className="text-2xl">🏪</span>
        </div>
        <div>
          <h2 className="text-2xl font-bold text-gray-800">Branch Recommendations</h2>
          <p className="text-gray-700 font-medium">Top {data.length} branch recommendations for User {userId}</p>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
          <div className="flex items-center">
            <div className="w-12 h-12 bg-purple-100 rounded-xl flex items-center justify-center mr-4">
              <span className="text-purple-600 text-xl">🎯</span>
            </div>
            <div>
              <div className="text-2xl font-bold text-gray-800">{data.length}</div>
              <div className="text-sm text-gray-700 font-medium">Total Recommendations</div>
            </div>
          </div>
        </div>
        
        <div className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
          <div className="flex items-center">
            <div className="w-12 h-12 bg-green-100 rounded-xl flex items-center justify-center mr-4">
              <span className="text-green-600 text-xl">✅</span>
            </div>
            <div>
              <div className="text-2xl font-bold text-gray-800">{data.filter(b => b.is_visited).length}</div>
              <div className="text-sm text-gray-700 font-medium">Visited Branches</div>
            </div>
          </div>
        </div>
        
        <div className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
          <div className="flex items-center">
            <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center mr-4">
              <span className="text-blue-600 text-xl">📊</span>
            </div>
            <div>
              <div className="text-2xl font-bold text-gray-800">{(data.reduce((sum, b) => sum + b.recommendation_score, 0) / data.length * 100).toFixed(1)}%</div>
              <div className="text-sm text-gray-700 font-medium">Average Score</div>
            </div>
          </div>
        </div>
      </div>

      {/* Controls */}
      <div className="bg-white rounded-xl p-6 shadow-lg border border-gray-100 mb-8">
        <div className="flex flex-wrap gap-4 items-center">
          <div className="flex items-center space-x-2">
            <label className="text-sm font-medium text-gray-700">Sort by:</label>
            <select 
              value={sortBy} 
              onChange={(e) => setSortBy(e.target.value as any)}
              className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-purple-500 focus:border-transparent"
            >
              <option value="score">Recommendation Score</option>
              <option value="visited">Visit Status</option>
              <option value="branch">Branch ID</option>
            </select>
          </div>
          
          <div className="flex items-center space-x-2">
            <label className="text-sm font-medium text-gray-700">Filter:</label>
            <select 
              value={filterBy} 
              onChange={(e) => setFilterBy(e.target.value as any)}
              className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-purple-500 focus:border-transparent"
            >
              <option value="all">All Branches</option>
              <option value="visited">Visited Only</option>
              <option value="not_visited">Not Visited</option>
            </select>
          </div>
          
          <div className="ml-auto text-sm text-gray-700 font-medium">
            Showing {sortedData.length} of {data.length} recommendations
          </div>
        </div>
      </div>

      {/* Branch List */}
      <div className="space-y-4">
        {sortedData.map((branch, index) => (
          <div 
            key={branch.branch_id} 
            className={`bg-white rounded-xl p-6 shadow-lg border border-gray-100 hover:shadow-xl transition-all duration-300 hover:-translate-y-1 ${
              branch.is_visited ? 'ring-2 ring-green-200' : ''
            }`}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center flex-1">
                {/* Branch Info */}
                <div className="flex items-center mr-6">
                  <div className={`w-16 h-16 rounded-xl flex items-center justify-center mr-4 ${
                    branch.is_visited ? 'bg-green-100' : 'bg-purple-100'
                  }`}>
                    <span className={`font-bold text-xl ${
                      branch.is_visited ? 'text-green-600' : 'text-purple-600'
                    }`}>
                      {branch.branch_id}
                    </span>
                  </div>
                  <div>
                    <h3 className="font-bold text-gray-900 text-lg">
                      {branch.branch_title || `Branch ${branch.branch_id}`}
                    </h3>
                    <div className="flex items-center space-x-4 text-sm text-gray-700">
                      {branch.score_breakdown?.cuisine_match && (
                        <span className="flex items-center">
                          <span className="w-2 h-2 bg-blue-500 rounded-full mr-1"></span>
                          <span className="font-medium">Cuisine: {(branch.score_breakdown.cuisine_match * 100).toFixed(0)}%</span>
                        </span>
                      )}
                      {branch.score_breakdown?.rating && (
                        <span className="flex items-center">
                          <span className="w-2 h-2 bg-yellow-500 rounded-full mr-1"></span>
                          <span className="font-medium">Rating: {(branch.score_breakdown.rating * 100).toFixed(0)}%</span>
                        </span>
                      )}
                      {branch.score_breakdown?.popularity && (
                        <span className="flex items-center">
                          <span className="w-2 h-2 bg-green-500 rounded-full mr-1"></span>
                          <span className="font-medium">Popularity: {(branch.score_breakdown.popularity * 100).toFixed(0)}%</span>
                        </span>
                      )}
                      {branch.score_breakdown?.novelty && (
                        <span className="flex items-center">
                          <span className="w-2 h-2 bg-purple-500 rounded-full mr-1"></span>
                          <span className="font-medium">Novelty: {(branch.score_breakdown.novelty * 100).toFixed(0)}%</span>
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                {/* Visit Status */}
                <div className="flex items-center mr-6">
                  {branch.is_visited ? (
                    <div className="flex items-center px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm font-semibold border border-green-200">
                      <span className="mr-1">✅</span>
                      Visited
                    </div>
                  ) : (
                    <div className="flex items-center px-3 py-1 bg-gray-100 text-gray-700 rounded-full text-sm font-semibold border border-gray-200">
                      <span className="mr-1">📍</span>
                      Not Visited
                    </div>
                  )}
                </div>
              </div>
              
              {/* Score Display */}
              <div className="text-right">
                <div className={`inline-flex items-center px-4 py-2 rounded-full text-xl font-bold border-2 ${getScoreColor(branch.recommendation_score)}`}>
                  {(branch.recommendation_score * 100).toFixed(1)}%
                </div>
                <div className="mt-2">
                  <div className="w-24 bg-gray-200 rounded-full h-2 overflow-hidden">
                    <div 
                      className={`h-2 rounded-full bg-gradient-to-r ${getScoreGradient(branch.recommendation_score)} transition-all duration-1000`}
                      style={{ width: `${branch.recommendation_score * 100}%` }}
                    ></div>
                  </div>
                </div>
                <div className="text-xs text-gray-600 mt-1 font-medium">#{index + 1}</div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Load More Button */}
      {data.length >= 20 && (
        <div className="text-center mt-8">
          <button className="px-6 py-3 bg-gradient-to-r from-purple-500 to-pink-600 text-white rounded-xl font-medium hover:from-purple-600 hover:to-pink-700 transition-all duration-200 shadow-lg hover:shadow-xl">
            Load More Recommendations
          </button>
        </div>
      )}
    </div>
  );
}