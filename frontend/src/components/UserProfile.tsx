'use client';

import { useState, useEffect } from 'react';

interface UserProfileProps {
  userId: string;
  userData: any;
}

interface UserStats {
  total_orders: number;
  total_spent: number;
  average_order_price: number;
  favorite_cuisines: any[];
  favorite_branches: any[];
  preferred_categories: any[];
  preferred_menu_items: any[];
  top_zones: any[];
  most_frequent_location: any;
}

export default function UserProfile({ userId, userData }: UserProfileProps) {
  const [stats, setStats] = useState<UserStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'overview' | 'preferences' | 'zones' | 'items'>('overview');

  useEffect(() => {
    fetchUserStats();
  }, [userId]);

  const fetchUserStats = async () => {
    try {
      console.log(`Fetching stats for user ${userId}...`);
      const response = await fetch(`http://localhost:8000/api/users/${userId}/stats`);
      console.log('Stats response status:', response.status);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      console.log('Stats data received:', data);
      setStats(data);
    } catch (error) {
      console.error('Error fetching user stats:', error);
      // Set fallback data
      setStats({
        total_orders: 0,
        total_spent: 0,
        average_order_price: 0,
        favorite_cuisines: [],
        favorite_branches: [],
        preferred_categories: [],
        preferred_menu_items: [],
        top_zones: [],
        most_frequent_location: {}
      });
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-white/90 backdrop-blur-md rounded-2xl shadow-xl border border-gray-200 p-8">
        <div className="flex items-center mb-8">
          <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl flex items-center justify-center mr-4 animate-pulse">
            <span className="text-2xl">👤</span>
          </div>
          <div>
            <div className="h-6 bg-gray-200 rounded w-48 mb-2 animate-pulse"></div>
            <div className="h-4 bg-gray-200 rounded w-64 animate-pulse"></div>
          </div>
        </div>
        <div className="animate-pulse space-y-4">
          <div className="h-4 bg-gray-200 rounded w-3/4"></div>
          <div className="grid grid-cols-3 gap-4">
            <div className="h-16 bg-gray-200 rounded"></div>
            <div className="h-16 bg-gray-200 rounded"></div>
            <div className="h-16 bg-gray-200 rounded"></div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white/90 backdrop-blur-md rounded-2xl shadow-xl border border-gray-200 p-8">
      {/* Header */}
      <div className="flex items-center mb-8">
        <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl flex items-center justify-center mr-4">
          <span className="text-2xl">👤</span>
        </div>
        <div>
          <h2 className="text-2xl font-bold text-gray-800">User Profile</h2>
          <p className="text-gray-600">Comprehensive user behavior analysis</p>
        </div>
      </div>

      {/* User Basic Info */}
      <div className="bg-gray-50 backdrop-blur-md rounded-xl p-6 shadow-lg border border-gray-200 mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-xl font-bold text-gray-800 mb-2">
              {userData?.username || `User ${userId}`}
            </h3>
            <p className="text-gray-600 text-sm">
              User ID: {userId} • Created: {userData?.created_timestamp ? new Date(userData.created_timestamp).toLocaleDateString() : 'N/A'}
            </p>
          </div>
          <div className="text-right">
            <div className="text-2xl font-bold text-gray-800">{stats?.total_orders?.toLocaleString() || '0'}</div>
            <div className="text-sm text-gray-600">Total Orders</div>
          </div>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white/90 backdrop-blur-md rounded-xl p-6 border border-gray-200 shadow-xl hover:shadow-gray-300 transition-all duration-300 transform hover:-translate-y-2">
          <div className="flex items-center">
            <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center mr-4">
              <span className="text-blue-600 text-xl">📦</span>
            </div>
            <div>
              <div className="text-2xl font-bold text-gray-800">{stats?.total_orders?.toLocaleString() || '0'}</div>
              <div className="text-sm text-gray-600">Total Orders</div>
            </div>
          </div>
        </div>
        
        <div className="bg-white/90 backdrop-blur-md rounded-xl p-6 border border-gray-200 shadow-xl hover:shadow-gray-300 transition-all duration-300 transform hover:-translate-y-2">
          <div className="flex items-center">
            <div className="w-12 h-12 bg-green-100 rounded-xl flex items-center justify-center mr-4">
              <span className="text-green-600 text-xl">💰</span>
            </div>
            <div>
              <div className="text-2xl font-bold text-gray-800">${stats?.total_spent?.toLocaleString() || '0'}</div>
              <div className="text-sm text-gray-600">Total Spent</div>
            </div>
          </div>
        </div>
        
        <div className="bg-white/90 backdrop-blur-md rounded-xl p-6 border border-gray-200 shadow-xl hover:shadow-gray-300 transition-all duration-300 transform hover:-translate-y-2">
          <div className="flex items-center">
            <div className="w-12 h-12 bg-purple-100 rounded-xl flex items-center justify-center mr-4">
              <span className="text-purple-600 text-xl">📊</span>
            </div>
            <div>
              <div className="text-2xl font-bold text-gray-800">${stats?.average_order_price?.toFixed(2) || '0'}</div>
              <div className="text-sm text-gray-600">Avg Order Price</div>
            </div>
          </div>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="mb-6">
        <div className="flex space-x-1 bg-gray-100 backdrop-blur-md rounded-xl p-1 border border-gray-200">
          <button
            onClick={() => setActiveTab('overview')}
            className={`flex-1 py-3 px-4 rounded-lg font-medium transition-all duration-300 ${
              activeTab === 'overview' 
                ? 'bg-white text-gray-800 shadow-lg' 
                : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
            }`}
          >
            📊 Overview
          </button>
          <button
            onClick={() => setActiveTab('preferences')}
            className={`flex-1 py-3 px-4 rounded-lg font-medium transition-all duration-300 ${
              activeTab === 'preferences' 
                ? 'bg-white text-gray-800 shadow-lg' 
                : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
            }`}
          >
            🍽️ Preferences ({stats?.favorite_branches?.length || 0})
          </button>
          <button
            onClick={() => setActiveTab('zones')}
            className={`flex-1 py-3 px-4 rounded-lg font-medium transition-all duration-300 ${
              activeTab === 'zones' 
                ? 'bg-white text-gray-800 shadow-lg' 
                : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
            }`}
          >
            🗺️ Zones ({stats?.top_zones?.length || 0})
          </button>
          <button
            onClick={() => setActiveTab('items')}
            className={`flex-1 py-3 px-4 rounded-lg font-medium transition-all duration-300 ${
              activeTab === 'items' 
                ? 'bg-white text-gray-800 shadow-lg' 
                : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
            }`}
          >
            🍕 Items ({stats?.preferred_menu_items?.length || 0})
          </button>
        </div>
      </div>

      {/* Tab Content */}
      <div className="bg-white/90 backdrop-blur-md rounded-xl shadow-xl border border-gray-200 overflow-hidden">
        {activeTab === 'overview' && (
          <div className="p-8">
            <h3 className="text-xl font-bold text-gray-800 mb-6">📊 User Overview</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              <div className="space-y-6">
                <div className="flex items-center justify-between p-6 bg-gradient-to-r from-blue-50 to-blue-100 rounded-xl border border-blue-200 hover:shadow-lg transition-all duration-300 hover:-translate-y-1">
                  <div className="flex items-center">
                    <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center mr-4 shadow-sm">
                      <span className="text-blue-600 text-2xl">📦</span>
                    </div>
                    <div>
                      <div className="font-bold text-gray-800 text-lg">Total Orders</div>
                      <div className="text-sm text-gray-700 font-medium">{stats?.total_orders?.toLocaleString() || '0'} orders placed</div>
                    </div>
                  </div>
                  <div className="text-blue-600 font-bold text-xl">{stats?.total_orders?.toLocaleString() || '0'}</div>
                </div>
                
                <div className="flex items-center justify-between p-6 bg-gradient-to-r from-green-50 to-green-100 rounded-xl border border-green-200 hover:shadow-lg transition-all duration-300 hover:-translate-y-1">
                  <div className="flex items-center">
                    <div className="w-12 h-12 bg-green-100 rounded-xl flex items-center justify-center mr-4 shadow-sm">
                      <span className="text-green-600 text-2xl">💰</span>
                    </div>
                    <div>
                      <div className="font-bold text-gray-800 text-lg">Total Spent</div>
                      <div className="text-sm text-gray-700 font-medium">${stats?.total_spent?.toLocaleString() || '0'} total spending</div>
                    </div>
                  </div>
                  <div className="text-green-600 font-bold text-xl">${stats?.total_spent?.toLocaleString() || '0'}</div>
                </div>
              </div>
              
              <div className="space-y-6">
                <div className="flex items-center justify-between p-6 bg-gradient-to-r from-purple-50 to-purple-100 rounded-xl border border-purple-200 hover:shadow-lg transition-all duration-300 hover:-translate-y-1">
                  <div className="flex items-center">
                    <div className="w-12 h-12 bg-purple-100 rounded-xl flex items-center justify-center mr-4 shadow-sm">
                      <span className="text-purple-600 text-2xl">📊</span>
                    </div>
                    <div>
                      <div className="font-bold text-gray-800 text-lg">Average Order</div>
                      <div className="text-sm text-gray-700 font-medium">${stats?.average_order_price?.toFixed(2) || '0'} per order</div>
                    </div>
                  </div>
                  <div className="text-purple-600 font-bold text-xl">${stats?.average_order_price?.toFixed(2) || '0'}</div>
                </div>
                
                <div className="flex items-center justify-between p-6 bg-gradient-to-r from-orange-50 to-orange-100 rounded-xl border border-orange-200 hover:shadow-lg transition-all duration-300 hover:-translate-y-1">
                  <div className="flex items-center">
                    <div className="w-12 h-12 bg-orange-100 rounded-xl flex items-center justify-center mr-4 shadow-sm">
                      <span className="text-orange-600 text-2xl">🏪</span>
                    </div>
                    <div>
                      <div className="font-bold text-gray-800 text-lg">Favorite Branches</div>
                      <div className="text-sm text-gray-700 font-medium">{stats?.favorite_branches?.length || 0} preferred locations</div>
                    </div>
                  </div>
                  <div className="text-orange-600 font-bold text-xl">{stats?.favorite_branches?.length || 0}</div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'preferences' && (
          <div className="p-8">
            <h3 className="text-xl font-bold text-gray-800 mb-6">🍽️ User Preferences</h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              {/* Favorite Branches */}
              <div>
                <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                  <span className="text-blue-600 text-xl mr-2">🏪</span>
                  Favorite Branches
                </h4>
                {stats?.favorite_branches && stats.favorite_branches.length > 0 ? (
                  <div className="space-y-2">
                    {stats.favorite_branches.slice(0, 8).map((branch: any, index: number) => (
                      <div key={index} className="flex items-center justify-between p-3 bg-blue-50 rounded-lg border border-blue-200 hover:bg-blue-100 transition-colors duration-200">
                        <div className="flex items-center">
                          <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center mr-3">
                            <span className="text-blue-700 font-bold text-sm">{index + 1}</span>
                          </div>
                          <div className="font-medium text-gray-800">{branch}</div>
                        </div>
                        <div className="text-blue-600 text-sm font-medium">#{index + 1}</div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-6 bg-gray-50 rounded-lg border border-gray-200 text-center">
                    <span className="text-gray-400 text-2xl mb-2 block">🏪</span>
                    <div className="font-semibold text-gray-600 mb-2">No Branch Data</div>
                    <div className="text-sm text-gray-500">No favorite branches available</div>
                  </div>
                )}
              </div>

              {/* Favorite Cuisines */}
              <div>
                <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                  <span className="text-green-600 text-xl mr-2">🍽️</span>
                  Favorite Cuisines
                </h4>
                {stats?.favorite_cuisines && stats.favorite_cuisines.length > 0 ? (
                  <div className="space-y-2">
                    {stats.favorite_cuisines.slice(0, 8).map((cuisine: any, index: number) => (
                      <div key={index} className="flex items-center justify-between p-3 bg-green-50 rounded-lg border border-green-200 hover:bg-green-100 transition-colors duration-200">
                        <div className="flex items-center">
                          <div className="w-8 h-8 bg-green-100 rounded-lg flex items-center justify-center mr-3">
                            <span className="text-green-700 font-bold text-sm">{index + 1}</span>
                          </div>
                          <div className="font-medium text-gray-800">{cuisine}</div>
                        </div>
                        <div className="text-green-600 text-sm font-medium">#{index + 1}</div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-6 bg-gray-50 rounded-lg border border-gray-200 text-center">
                    <span className="text-gray-400 text-2xl mb-2 block">🍽️</span>
                    <div className="font-semibold text-gray-600 mb-2">No Cuisine Data</div>
                    <div className="text-sm text-gray-500">No favorite cuisines available</div>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {activeTab === 'zones' && (
          <div className="p-8">
            <h3 className="text-xl font-bold text-gray-800 mb-6">🗺️ Top Zones</h3>
            <p className="text-gray-700 mb-6 font-medium">Zones where this user orders most frequently</p>
            {stats?.top_zones && stats.top_zones.length > 0 ? (
              <div className="space-y-4">
                {stats.top_zones.slice(0, 10).map((zone: any, index: number) => (
                  <div key={index} className="flex items-center justify-between p-6 bg-gradient-to-r from-purple-50 to-indigo-50 rounded-xl border border-purple-200 hover:from-purple-100 hover:to-indigo-100 transition-all duration-200 hover:shadow-lg hover:-translate-y-1">
                    <div className="flex items-center">
                      <div className="w-12 h-12 bg-gradient-to-r from-purple-100 to-indigo-100 rounded-xl flex items-center justify-center mr-4 shadow-sm">
                        <span className="text-purple-700 font-bold text-lg">#{index + 1}</span>
                      </div>
                      <div>
                        <div className="font-bold text-gray-800 text-lg">Zone {zone.id}</div>
                        <div className="text-sm text-gray-700 font-medium">{zone.count} orders in this zone</div>
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="text-purple-600 font-bold text-xl">{zone.count.toLocaleString()}</div>
                      <div className="text-sm text-gray-700 font-medium">Orders</div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-12">
                <div className="w-20 h-20 bg-gradient-to-r from-gray-100 to-gray-200 rounded-full flex items-center justify-center mx-auto mb-4 shadow-sm">
                  <span className="text-gray-500 text-3xl">🗺️</span>
                </div>
                <h4 className="text-lg font-semibold text-gray-700 mb-2">No Zone Data</h4>
                <p className="text-gray-600">No zone information available for this user</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'items' && (
          <div className="p-8">
            <h3 className="text-xl font-bold text-gray-800 mb-6">🍕 Preferred Items</h3>
            <p className="text-gray-600 mb-6">Menu items this user orders most frequently</p>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              {/* Categories */}
              <div>
                <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                  <span className="text-orange-600 text-xl mr-2">📂</span>
                  Top Categories
                </h4>
                {stats?.preferred_categories && stats.preferred_categories.length > 0 ? (
                  <div className="space-y-3">
                    {stats.preferred_categories.slice(0, 8).map((category: any, index: number) => (
                      <div key={index} className="flex items-center justify-between p-4 bg-orange-50 rounded-lg border border-orange-200">
                        <div className="flex items-center">
                          <div className="w-8 h-8 bg-orange-100 rounded-lg flex items-center justify-center mr-3">
                            <span className="text-orange-700 font-bold text-sm">{index + 1}</span>
                          </div>
                          <div className="font-medium text-gray-800">Category {category.id}</div>
                        </div>
                        <div className="text-orange-600 font-bold">{category.count}</div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-6 bg-gray-50 rounded-lg border border-gray-200 text-center">
                    <span className="text-gray-400 text-2xl mb-2 block">📂</span>
                    <div className="font-semibold text-gray-600 mb-2">No Category Data</div>
                    <div className="text-sm text-gray-500">No category information available</div>
                  </div>
                )}
              </div>

              {/* Menu Items */}
              <div>
                <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                  <span className="text-red-600 text-xl mr-2">🍕</span>
                  Top Menu Items
                </h4>
                {stats?.preferred_menu_items && stats.preferred_menu_items.length > 0 ? (
                  <div className="space-y-3">
                    {stats.preferred_menu_items.slice(0, 8).map((item: any, index: number) => (
                      <div key={index} className="flex items-center justify-between p-4 bg-red-50 rounded-lg border border-red-200">
                        <div className="flex items-center">
                          <div className="w-8 h-8 bg-red-100 rounded-lg flex items-center justify-center mr-3">
                            <span className="text-red-700 font-bold text-sm">{index + 1}</span>
                          </div>
                          <div className="font-medium text-gray-800">Item {item.id}</div>
                        </div>
                        <div className="text-red-600 font-bold">{item.count}</div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-6 bg-gray-50 rounded-lg border border-gray-200 text-center">
                    <span className="text-gray-400 text-2xl mb-2 block">🍕</span>
                    <div className="font-semibold text-gray-600 mb-2">No Menu Data</div>
                    <div className="text-sm text-gray-500">No menu item information available</div>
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