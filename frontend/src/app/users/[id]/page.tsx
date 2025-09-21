'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import UserProfile from '../../../components/UserProfile';
import RecommendationComparison from '../../../components/RecommendationComparison';
import BranchRecommendations from '../../../components/BranchRecommendations';

export default function UserAnalysisPage() {
  const params = useParams();
  const router = useRouter();
  const userId = params.id as string;

  const [userData, setUserData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [activeSection, setActiveSection] = useState<'profile' | 'recommendations' | 'comparison'>('profile');

  useEffect(() => {
    if (userId) {
      fetchUserData();
    }
  }, [userId]);

  const fetchUserData = async () => {
    try {
      setLoading(true);
      console.log(`Fetching user data for user ${userId}...`);
      
      // Test backend connectivity first
      const healthResponse = await fetch('http://localhost:8000/health');
      console.log('Backend health check:', healthResponse.status);
      
      if (!healthResponse.ok) {
        throw new Error(`Backend not accessible: ${healthResponse.status}`);
      }
      
      // Fetch user data
      const url = `http://localhost:8000/api/users/${userId}`;
      console.log('Calling URL:', url);
      
      const response = await fetch(url);
      console.log('User data response status:', response.status);
      console.log('Response headers:', Object.fromEntries(response.headers.entries()));
      
      if (!response.ok) {
        const errorText = await response.text();
        console.error('Error response body:', errorText);
        throw new Error(`HTTP error! status: ${response.status} - ${errorText}`);
      }
      
      const data = await response.json();
      console.log('User data received:', data);
      setUserData(data);
    } catch (error) {
      console.error('Error fetching user data:', error);
      // Set fallback data
      setUserData({
        username: `User ${userId}`,
        email: 'N/A',
        created_timestamp: 'N/A'
      });
    } finally {
      setLoading(false);
    }
  };

  const getSectionIcon = (section: string) => {
    switch (section) {
      case 'profile': return '👤';
      case 'recommendations': return '🏪';
      case 'comparison': return '🎯';
      default: return '📊';
    }
  };

  const getSectionTitle = (section: string) => {
    switch (section) {
      case 'profile': return 'User Profile';
      case 'recommendations': return 'Branch Recommendations';
      case 'comparison': return 'Recommendation Analysis';
      default: return 'Analytics';
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
        <div className="flex items-center justify-center min-h-screen">
          <div className="text-center">
            <div className="w-16 h-16 border-4 border-gray-300 border-t-blue-500 rounded-full animate-spin mx-auto mb-4"></div>
            <div className="text-gray-700 text-xl font-semibold">Loading User Data...</div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
      {/* Animated Background */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-purple-200 rounded-full mix-blend-multiply filter blur-xl opacity-30 animate-pulse"></div>
        <div className="absolute -bottom-40 -left-40 w-80 h-80 bg-blue-200 rounded-full mix-blend-multiply filter blur-xl opacity-30 animate-pulse"></div>
        <div className="absolute top-40 left-40 w-80 h-80 bg-pink-200 rounded-full mix-blend-multiply filter blur-xl opacity-30 animate-pulse"></div>
      </div>

      {/* Header */}
      <header className="relative z-10 bg-white/80 backdrop-blur-md border-b border-gray-200 shadow-2xl">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-4xl font-bold text-gray-800 mb-2 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                {getSectionIcon(activeSection)} {getSectionTitle(activeSection)}
              </h1>
              <p className="text-gray-600 text-lg">
                User {userId} - {userData?.username || 'Loading...'}
              </p>
            </div>
            <button
              onClick={() => router.push('/')}
              className="px-6 py-3 bg-white backdrop-blur-md text-gray-700 rounded-2xl hover:bg-gray-50 transition-all duration-300 transform hover:scale-105 shadow-lg border border-gray-200"
            >
              ← Back to Dashboard
            </button>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="bg-white/90 backdrop-blur-md rounded-2xl p-2 border border-gray-200 shadow-2xl">
          <div className="flex space-x-2">
            <button
              onClick={() => setActiveSection('profile')}
              className={`flex-1 py-4 px-6 rounded-xl font-semibold transition-all duration-300 ${
                activeSection === 'profile'
                  ? 'bg-white text-gray-800 shadow-lg'
                  : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
              }`}
            >
              <span className="text-xl mr-2">👤</span>
              User Profile
            </button>
            <button
              onClick={() => setActiveSection('recommendations')}
              className={`flex-1 py-4 px-6 rounded-xl font-semibold transition-all duration-300 ${
                activeSection === 'recommendations'
                  ? 'bg-white text-gray-800 shadow-lg'
                  : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
              }`}
            >
              <span className="text-xl mr-2">🏪</span>
              Branch Recommendations
            </button>
            <button
              onClick={() => setActiveSection('comparison')}
              className={`flex-1 py-4 px-6 rounded-xl font-semibold transition-all duration-300 ${
                activeSection === 'comparison'
                  ? 'bg-white text-gray-800 shadow-lg'
                  : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
              }`}
            >
              <span className="text-xl mr-2">🎯</span>
              Recommendation Analysis
            </button>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-12">
        <div className="space-y-8">
          {activeSection === 'profile' && (
            <div className="animate-fadeIn">
              <UserProfile userId={userId} userData={userData} />
            </div>
          )}

          {activeSection === 'recommendations' && (
            <div className="animate-fadeIn">
              <BranchRecommendations userId={userId} />
            </div>
          )}

          {activeSection === 'comparison' && (
            <div className="animate-fadeIn">
              <RecommendationComparison userId={userId} />
            </div>
          )}
        </div>
      </main>

      {/* Floating Action Button */}
      <div className="fixed bottom-8 right-8 z-20">
        <div className="flex flex-col space-y-4">
          <button
            onClick={() => setActiveSection('profile')}
            className={`w-14 h-14 rounded-full shadow-2xl transition-all duration-300 transform hover:scale-110 ${
              activeSection === 'profile'
                ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white'
                : 'bg-white/90 backdrop-blur-md text-gray-600 hover:text-gray-800 border border-gray-200'
            }`}
            title="User Profile"
          >
            👤
          </button>
          <button
            onClick={() => setActiveSection('recommendations')}
            className={`w-14 h-14 rounded-full shadow-2xl transition-all duration-300 transform hover:scale-110 ${
              activeSection === 'recommendations'
                ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white'
                : 'bg-white/90 backdrop-blur-md text-gray-600 hover:text-gray-800 border border-gray-200'
            }`}
            title="Branch Recommendations"
          >
            🏪
          </button>
          <button
            onClick={() => setActiveSection('comparison')}
            className={`w-14 h-14 rounded-full shadow-2xl transition-all duration-300 transform hover:scale-110 ${
              activeSection === 'comparison'
                ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white'
                : 'bg-white/90 backdrop-blur-md text-gray-600 hover:text-gray-800 border border-gray-200'
            }`}
            title="Recommendation Analysis"
          >
            🎯
          </button>
        </div>
      </div>
    </div>
  );
}