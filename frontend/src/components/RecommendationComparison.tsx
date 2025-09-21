'use client';

import { useState, useEffect } from 'react';

interface RecommendationComparisonProps {
  userId: string;
}

interface ComparisonData {
  user_id: number;
  actual_orders: any[];
  recommended_branches: any[];
  recommendation_effectiveness: number;
  overlap_analysis: any;
  missed_opportunities: any[];
  over_recommendations: any[];
}

export default function RecommendationComparison({ userId }: RecommendationComparisonProps) {
  const [data, setData] = useState<ComparisonData | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'overview' | 'orders' | 'recommendations' | 'analysis'>('overview');

  useEffect(() => {
    fetchComparisonData();
  }, [userId]);

  const fetchComparisonData = async () => {
    try {
      setLoading(true);
      console.log(`Fetching comparison data for user ${userId}...`);
      const response = await fetch(`http://localhost:8000/api/recommendations/user/${userId}/comparison?days=30`);
      console.log('Comparison response status:', response.status);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const comparisonData = await response.json();
      console.log('Comparison data received:', comparisonData);
      setData(comparisonData);
    } catch (error) {
      console.error('Error fetching comparison data:', error);
      // Set fallback data to prevent UI crashes
      setData({
        user_id: parseInt(userId),
        username: `User ${userId}`,
        actual_orders: [],
        recommended_branches: [],
        recommendation_effectiveness: 0,
        overlap_analysis: {
          overlap_count: 0,
          overlap_percentage: 0,
          missed_count: 0,
          over_recommendation_count: 0
        },
        missed_opportunities: [],
        over_recommendations: []
      });
    } finally {
      setLoading(false);
    }
  };


  if (loading) {
    return (
      <div className="bg-white/90 backdrop-blur-md rounded-3xl shadow-2xl border border-gray-200 p-8">
        <div className="flex items-center mb-8">
          <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl flex items-center justify-center mr-4 animate-pulse">
            <span className="text-white text-2xl">🎯</span>
          </div>
          <div>
            <h2 className="text-2xl font-bold text-gray-800">Recommendation Analysis</h2>
            <p className="text-gray-600">Analyzing recommendation effectiveness...</p>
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

  if (!data) {
    return (
      <div className="bg-gradient-to-br from-white to-gray-50 rounded-2xl shadow-xl border border-gray-200 p-8">
        <div className="flex items-center mb-8">
          <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl flex items-center justify-center mr-4">
            <span className="text-2xl">🎯</span>
          </div>
          <div>
            <h2 className="text-2xl font-bold text-gray-800">Recommendation Analysis</h2>
            <p className="text-gray-600">No recommendation data available</p>
          </div>
        </div>
        <div className="text-center py-16">
          <div className="w-24 h-24 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-6">
            <span className="text-4xl">📊</span>
          </div>
          <h3 className="text-xl font-semibold text-gray-700 mb-2">No Data Available</h3>
          <p className="text-gray-500">This user has no recommendation comparison data</p>
        </div>
      </div>
    );
  }

  const effectiveness = data?.recommendation_effectiveness || 0;

  return (
    <div className="bg-gradient-to-br from-white to-gray-50 rounded-2xl shadow-xl border border-gray-200 p-8">
      {/* Header */}
      <div className="flex items-center mb-8">
        <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl flex items-center justify-center mr-4">
          <span className="text-2xl">🎯</span>
        </div>
        <div>
          <h2 className="text-2xl font-bold text-gray-800">Recommendation Analysis</h2>
          <p className="text-gray-600">Comparing actual orders vs recommendations for User {userId}</p>
        </div>
      </div>

      {/* Recommendation Summary */}
      <div className="mb-8">
        <div className="bg-white rounded-2xl p-8 shadow-lg border border-gray-100">
          <div className="text-center">
            <div className="text-sm font-medium text-gray-600 mb-2">Recommendation Summary</div>
            <div className="text-2xl font-bold text-gray-800 mb-4">
              {data?.actual_orders?.length || 0} Orders • {data?.recommended_branches?.length || 0} Recommendations
            </div>
            <p className="text-sm text-gray-500">
              Monitoring actual user behavior vs system recommendations
            </p>
          </div>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-white rounded-xl p-6 shadow-lg border border-gray-100 hover:shadow-xl transition-all duration-300 hover:-translate-y-1">
          <div className="flex items-center">
            <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center mr-4">
              <span className="text-blue-600 text-xl">📦</span>
            </div>
            <div>
              <div className="text-2xl font-bold text-gray-800">{data?.actual_orders?.length || 0}</div>
              <div className="text-sm text-gray-600">Branches Ordered</div>
            </div>
          </div>
        </div>
        
        <div className="bg-white rounded-xl p-6 shadow-lg border border-gray-100 hover:shadow-xl transition-all duration-300 hover:-translate-y-1">
          <div className="flex items-center">
            <div className="w-12 h-12 bg-green-100 rounded-xl flex items-center justify-center mr-4">
              <span className="text-green-600 text-xl">🎯</span>
            </div>
            <div>
              <div className="text-2xl font-bold text-gray-800">{data?.recommended_branches?.length || 0}</div>
              <div className="text-sm text-gray-600">Branches Recommended</div>
            </div>
          </div>
        </div>
        
        <div className="bg-white rounded-xl p-6 shadow-lg border border-gray-100 hover:shadow-xl transition-all duration-300 hover:-translate-y-1">
          <div className="flex items-center">
            <div className="w-12 h-12 bg-purple-100 rounded-xl flex items-center justify-center mr-4">
              <span className="text-purple-600 text-xl">✅</span>
            </div>
            <div>
              <div className="text-2xl font-bold text-gray-800">{data?.overlap_analysis?.overlap_count || 0}</div>
              <div className="text-sm text-gray-600">Successful Matches</div>
            </div>
          </div>
        </div>
        
        <div className="bg-white rounded-xl p-6 shadow-lg border border-gray-100 hover:shadow-xl transition-all duration-300 hover:-translate-y-1">
          <div className="flex items-center">
            <div className="w-12 h-12 bg-orange-100 rounded-xl flex items-center justify-center mr-4">
              <span className="text-orange-600 text-xl">⚠️</span>
            </div>
            <div>
              <div className="text-2xl font-bold text-gray-800">{data?.overlap_analysis?.missed_count || 0}</div>
              <div className="text-sm text-gray-600">Missed Opportunities</div>
            </div>
          </div>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="mb-6">
        <div className="flex space-x-1 bg-gray-100 rounded-xl p-1">
          <button
            onClick={() => setActiveTab('overview')}
            className={`flex-1 py-3 px-4 rounded-lg font-medium transition-all duration-200 ${
              activeTab === 'overview' 
                ? 'bg-white text-blue-600 shadow-sm' 
                : 'text-gray-600 hover:text-gray-800'
            }`}
          >
            📊 Overview
          </button>
          <button
            onClick={() => setActiveTab('orders')}
            className={`flex-1 py-3 px-4 rounded-lg font-medium transition-all duration-200 ${
              activeTab === 'orders' 
                ? 'bg-white text-green-600 shadow-sm' 
                : 'text-gray-600 hover:text-gray-800'
            }`}
          >
            📦 Orders ({data?.actual_orders?.length || 0})
          </button>
          <button
            onClick={() => setActiveTab('recommendations')}
            className={`flex-1 py-3 px-4 rounded-lg font-medium transition-all duration-200 ${
              activeTab === 'recommendations' 
                ? 'bg-white text-purple-600 shadow-sm' 
                : 'text-gray-600 hover:text-gray-800'
            }`}
          >
            🎯 Recommendations ({data?.recommended_branches?.length || 0})
          </button>
          <button
            onClick={() => setActiveTab('analysis')}
            className={`flex-1 py-3 px-4 rounded-lg font-medium transition-all duration-200 ${
              activeTab === 'analysis' 
                ? 'bg-white text-orange-600 shadow-sm' 
                : 'text-gray-600 hover:text-gray-800'
            }`}
          >
            🔍 Analysis
          </button>
        </div>
      </div>

      {/* Tab Content */}
      <div className="bg-white rounded-xl shadow-lg border border-gray-100 overflow-hidden">
        {activeTab === 'overview' && (
          <div className="p-8">
            <h3 className="text-xl font-bold text-gray-800 mb-6">📊 Recommendation Overview</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              <div className="space-y-6">
                <div className="flex items-center justify-between p-6 bg-green-50 rounded-xl border border-green-200">
                  <div className="flex items-center">
                    <span className="text-green-600 text-2xl mr-4">✅</span>
                    <div>
                      <div className="font-bold text-gray-800 text-lg">Successful Matches</div>
                      <div className="text-sm text-gray-600">{data?.overlap_analysis?.overlap_count || 0} recommendations led to orders</div>
                    </div>
                  </div>
                  <div className="text-green-600 font-bold text-xl">{data?.overlap_analysis?.overlap_count || 0}</div>
                </div>
                
                <div className="flex items-center justify-between p-6 bg-blue-50 rounded-xl border border-blue-200">
                  <div className="flex items-center">
                    <span className="text-blue-600 text-2xl mr-4">📦</span>
                    <div>
                      <div className="font-bold text-gray-800 text-lg">Total Orders</div>
                      <div className="text-sm text-gray-600">{data?.actual_orders?.length || 0} unique branches ordered</div>
                    </div>
                  </div>
                  <div className="text-blue-600 font-bold text-xl">{data?.actual_orders?.length || 0}</div>
                </div>
              </div>
              
              <div className="space-y-6">
                <div className="flex items-center justify-between p-6 bg-purple-50 rounded-xl border border-purple-200">
                  <div className="flex items-center">
                    <span className="text-purple-600 text-2xl mr-4">🎯</span>
                    <div>
                      <div className="font-bold text-gray-800 text-lg">Total Recommendations</div>
                      <div className="text-sm text-gray-600">{data?.recommended_branches?.length || 0} branches recommended</div>
                    </div>
                  </div>
                  <div className="text-purple-600 font-bold text-xl">{data?.recommended_branches?.length || 0}</div>
                </div>
                
                <div className="flex items-center justify-between p-6 bg-orange-50 rounded-xl border border-orange-200">
                  <div className="flex items-center">
                    <span className="text-orange-600 text-2xl mr-4">⚠️</span>
                    <div>
                      <div className="font-bold text-gray-800 text-lg">Missed Opportunities</div>
                      <div className="text-sm text-gray-600">{data?.overlap_analysis?.missed_count || 0} branches ordered but not recommended</div>
                    </div>
                  </div>
                  <div className="text-orange-600 font-bold text-xl">{data?.overlap_analysis?.missed_count || 0}</div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'orders' && (
          <div className="p-8">
            <h3 className="text-xl font-bold text-gray-800 mb-6">📦 Actual Orders</h3>
            <p className="text-gray-600 mb-6">Branches that the user actually ordered from</p>
            {data?.actual_orders?.length > 0 ? (
              <div className="space-y-4">
                {data.actual_orders.slice(0, 10).map((order, index) => (
                  <div key={index} className="flex items-center justify-between p-6 bg-green-50 rounded-xl border border-green-200 hover:bg-green-100 transition-all duration-200 hover:shadow-md">
                    <div className="flex items-center">
                      <div className="w-12 h-12 bg-green-100 rounded-xl flex items-center justify-center mr-4">
                        <span className="text-green-600 font-bold text-lg">{order.branch_id}</span>
                      </div>
                      <div>
                        <div className="font-bold text-gray-800 text-lg">Branch {order.branch_id}</div>
                        <div className="text-sm text-gray-600">{order.order_count} orders placed</div>
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="text-green-600 font-bold text-lg">${order.total_spent?.toLocaleString() || '0'}</div>
                      <div className="text-sm text-gray-500">Total spent</div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-12">
                <div className="w-20 h-20 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span className="text-gray-400 text-3xl">📦</span>
                </div>
                <h4 className="text-lg font-semibold text-gray-700 mb-2">No Orders Found</h4>
                <p className="text-gray-500">This user has no order history</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'recommendations' && (
          <div className="p-8">
            <h3 className="text-xl font-bold text-gray-800 mb-6">🎯 Recommendations</h3>
            <p className="text-gray-600 mb-6">Branches that were recommended to this user</p>
            {data?.recommended_branches?.length > 0 ? (
              <div className="space-y-4">
                {data.recommended_branches.slice(0, 10).map((rec, index) => (
                  <div key={index} className="flex items-center justify-between p-6 bg-purple-50 rounded-xl border border-purple-200 hover:bg-purple-100 transition-all duration-200 hover:shadow-md">
                    <div className="flex items-center">
                      <div className="w-12 h-12 bg-purple-100 rounded-xl flex items-center justify-center mr-4">
                        <span className="text-purple-600 font-bold text-lg">{rec.branch_id}</span>
                      </div>
                      <div>
                        <div className="font-bold text-gray-800 text-lg">Branch {rec.branch_id}</div>
                        <div className="text-sm text-gray-600">Zone {rec.zone_id}</div>
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="text-purple-600 font-bold text-lg">{(rec.recommendation_score * 100).toFixed(1)}%</div>
                      <div className="text-sm text-gray-500">Recommendation score</div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-12">
                <div className="w-20 h-20 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span className="text-gray-400 text-3xl">🎯</span>
                </div>
                <h4 className="text-lg font-semibold text-gray-700 mb-2">No Recommendations Found</h4>
                <p className="text-gray-500">This user has no recommendation data</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'analysis' && (
          <div className="p-8">
            <h3 className="text-xl font-bold text-gray-800 mb-6">🔍 Detailed Analysis</h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              {/* Missed Opportunities */}
              <div>
                <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                  <span className="text-red-600 text-xl mr-2">🚫</span>
                  Missed Opportunities
                </h4>
                {data?.missed_opportunities && data.missed_opportunities.length > 0 ? (
                  <div className="space-y-3">
                    {data.missed_opportunities.slice(0, 5).map((item, index) => (
                      <div key={index} className="p-4 bg-red-50 rounded-lg border border-red-200">
                        <div className="font-semibold text-gray-800">Branch {item.branch_id}</div>
                        <div className="text-sm text-gray-600">{item.order_count || 'N/A'} orders placed</div>
                        <div className="text-xs text-red-600 mt-1">Ordered but not recommended</div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-6 bg-green-50 rounded-lg border border-green-200 text-center">
                    <span className="text-green-600 text-2xl mb-2 block">✅</span>
                    <div className="font-semibold text-green-800">No Missed Opportunities!</div>
                    <div className="text-sm text-green-600">All ordered branches were properly recommended</div>
                  </div>
                )}
              </div>

              {/* Over-recommendations */}
              <div>
                <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                  <span className="text-yellow-600 text-xl mr-2">⚠️</span>
                  Over-recommendations
                </h4>
                {data?.over_recommendations && data.over_recommendations.length > 0 ? (
                  <div className="space-y-3">
                    {data.over_recommendations.slice(0, 5).map((item, index) => (
                      <div key={index} className="p-4 bg-yellow-50 rounded-lg border border-yellow-200">
                        <div className="font-semibold text-gray-800">Branch {item.branch_id}</div>
                        <div className="text-sm text-gray-600">{item.reason || 'Recommended but not ordered'}</div>
                        <div className="text-xs text-yellow-600 mt-1">Recommended but not ordered</div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-6 bg-green-50 rounded-lg border border-green-200 text-center">
                    <span className="text-green-600 text-2xl mb-2 block">🎯</span>
                    <div className="font-semibold text-green-800">Perfect Recommendations!</div>
                    <div className="text-sm text-green-600">All recommendations led to actual orders</div>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}