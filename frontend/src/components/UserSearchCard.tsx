'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';

interface UserSearchCardProps {
  onUserSelect: (user: any) => void;
}

export default function UserSearchCard({ onUserSelect }: UserSearchCardProps) {
  const [userId, setUserId] = useState('');
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  const handleSearch = async () => {
    if (!userId.trim()) return;
    
    setLoading(true);
    try {
      // Navigate to user analysis page
      router.push(`/users/${userId}`);
    } catch (error) {
      console.error('Error searching user:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-lg border border-gray-100 p-6 hover:shadow-xl transition-shadow">
      <h2 className="text-xl font-bold text-gray-800 mb-4">
        🔍 Search User Recommendation Analysis
      </h2>
      
      <div className="flex gap-4">
        <div className="flex-1">
          <label htmlFor="userId" className="block text-sm font-medium text-gray-700 mb-2">
            User ID
          </label>
          <input
            type="number"
            id="userId"
            value={userId}
            onChange={(e) => setUserId(e.target.value)}
            placeholder="Enter user ID (e.g., 1, 47)"
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          />
        </div>
        
        <div className="flex items-end">
          <button
            onClick={handleSearch}
            disabled={loading || !userId.trim()}
            className="px-8 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg hover:from-blue-700 hover:to-purple-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed font-semibold shadow-lg hover:shadow-xl transition-all duration-200"
          >
            {loading ? 'Searching...' : 'Analyze User'}
          </button>
        </div>
      </div>
      
      <p className="text-sm text-gray-500 mt-3">
        Enter a user ID to analyze their recommendation effectiveness and behavior patterns.
      </p>
    </div>
  );
}
