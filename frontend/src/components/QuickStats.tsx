'use client';

import { useState, useEffect } from 'react';

interface StatsData {
  totalUsers: number;
  totalRecommendations: number;
  avgEffectiveness: number;
  systemHealth: string;
}

export default function QuickStats() {
  const [stats, setStats] = useState<StatsData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      // Fetch from multiple endpoints to get comprehensive stats
      const [qualityResponse, dashboardResponse] = await Promise.all([
        fetch('http://localhost:8000/api/recommendations/quality-metrics'),
        fetch('http://localhost:8000/api/dashboard/quick-stats')
      ]);

      const qualityData = await qualityResponse.json();
      const dashboardData = await dashboardResponse.json();

      setStats({
        totalUsers: dashboardData.total_users || 0,
        totalRecommendations: dashboardData.total_recommendations || 0,
        avgEffectiveness: qualityData.accuracy_score || 0,
        systemHealth: qualityData.overall_score > 60 ? 'Good' : 'Needs Attention'
      });
    } catch (error) {
      console.error('Error fetching stats:', error);
      // Fallback data
      setStats({
        totalUsers: 0,
        totalRecommendations: 0,
        avgEffectiveness: 0,
        systemHealth: 'Unknown'
      });
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow-sm border p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">📊 Quick Stats</h2>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="animate-pulse">
              <div className="h-4 bg-gray-200 rounded mb-2"></div>
              <div className="h-8 bg-gray-200 rounded"></div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl shadow-lg border border-gray-100 p-6">
      <h2 className="text-xl font-bold text-gray-800 mb-6">📊 Quick Stats</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="text-center p-6 bg-white rounded-xl border-2 border-blue-200 hover:shadow-lg transition-shadow">
          <div className="text-3xl font-bold text-blue-800 mb-2">
            {stats?.totalUsers.toLocaleString() || '0'}
          </div>
          <div className="text-sm font-semibold text-gray-700">Total Users</div>
        </div>
        
        <div className="text-center p-6 bg-white rounded-xl border-2 border-green-200 hover:shadow-lg transition-shadow">
          <div className="text-3xl font-bold text-green-800 mb-2">
            {stats?.totalRecommendations.toLocaleString() || '0'}
          </div>
          <div className="text-sm font-semibold text-gray-700">Recommendations</div>
        </div>
        
        <div className="text-center p-6 bg-white rounded-xl border-2 border-purple-200 hover:shadow-lg transition-shadow">
          <div className="text-3xl font-bold text-purple-800 mb-2">
            {stats?.avgEffectiveness.toFixed(1) || '0'}%
          </div>
          <div className="text-sm font-semibold text-gray-700">Avg Effectiveness</div>
        </div>
        
        <div className="text-center p-6 bg-white rounded-xl border-2 border-orange-200 hover:shadow-lg transition-shadow">
          <div className="text-3xl font-bold text-orange-800 mb-2">
            {stats?.systemHealth || 'Unknown'}
          </div>
          <div className="text-sm font-semibold text-gray-700">System Health</div>
        </div>
      </div>
    </div>
  );
}
