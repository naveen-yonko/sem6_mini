import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  ActivityIndicator,
  StyleSheet,
  SafeAreaView,
} from 'react-native';
import axios from 'axios';

const API_URL = 'http://localhost:5000/api';

const PeeringApp = () => {
  const [sourceAS, setSourceAS] = useState('AS64512');
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [algorithms, setAlgorithms] = useState([]);
  const [apiStatus, setApiStatus] = useState('checking');

  useEffect(() => {
    checkHealth();
    fetchAlgorithms();
  }, []);

  const checkHealth = async () => {
    try {
      const response = await axios.get(`${API_URL}/health`);
      setApiStatus(response.data.model_loaded ? 'ready' : 'not_ready');
    } catch (error) {
      setApiStatus('error');
      console.log('API error:', error.message);
    }
  };

  const fetchAlgorithms = async () => {
    try {
      const response = await axios.get(`${API_URL}/algorithms`);
      setAlgorithms(response.data.algorithms || []);
    } catch (error) {
      console.log('Error fetching algorithms:', error);
    }
  };

  const getRecommendations = async () => {
    if (!sourceAS.trim()) {
      alert('Please enter a valid AS number');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API_URL}/recommend`, {
        source_as: sourceAS,
        top_k: 5,
      });

      if (response.data.recommendations) {
        setRecommendations(response.data.recommendations);
      }
    } catch (error) {
      alert('Error: ' + (error.response?.data?.error || error.message));
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        {/* Header */}
        <View style={styles.header}>
          <Text style={styles.title}>🌐 Peering Partner</Text>
          <Text style={styles.subtitle}>Recommendation System</Text>
        </View>

        {/* API Status */}
        <View style={[styles.statusCard, { backgroundColor: apiStatus === 'ready' ? '#4CAF50' : '#FF9800' }]}>
          <Text style={styles.statusText}>
            API Status: {apiStatus === 'ready' ? '✓ Ready' : '⚠ ' + apiStatus}
          </Text>
        </View>

        {/* Algorithm Info */}
        {algorithms.length > 0 && (
          <View style={styles.algorithmCard}>
            <Text style={styles.cardTitle}>🔧 Algorithms ({algorithms.length})</Text>
            {algorithms.map((algo, idx) => (
              <View key={idx} style={styles.algoItem}>
                <Text style={styles.algoName}>{algo.name}</Text>
                <Text style={styles.algoType}>{algo.type}</Text>
              </View>
            ))}
          </View>
        )}

        {/* Input Section */}
        <View style={styles.inputSection}>
          <Text style={styles.label}>Source AS Number</Text>
          <TextInput
            style={styles.input}
            placeholder="e.g., AS64512"
            value={sourceAS}
            onChangeText={setSourceAS}
            editable={!loading}
          />
          <TouchableOpacity
            style={[styles.button, loading && styles.buttonDisabled]}
            onPress={getRecommendations}
            disabled={loading}
          >
            {loading ? (
              <ActivityIndicator color="#fff" />
            ) : (
              <Text style={styles.buttonText}>Get Recommendations</Text>
            )}
          </TouchableOpacity>
        </View>

        {/* Recommendations */}
        {recommendations.length > 0 && (
          <View style={styles.recommendationsSection}>
            <Text style={styles.cardTitle}>⭐ Top Recommendations</Text>
            {recommendations.map((rec, idx) => (
              <View key={idx} style={styles.recommendationCard}>
                <View style={styles.recHeader}>
                  <Text style={styles.rank}>#{idx + 1}</Text>
                  <Text style={styles.asNumber}>{rec.as_number}</Text>
                  <Text style={styles.score}>{(rec.confidence * 100).toFixed(1)}%</Text>
                </View>
                <View style={styles.recDetails}>
                  <Text style={styles.recDetail}>📍 {rec.network_type}</Text>
                  <Text style={styles.recDetail}>🌍 {rec.geographic_location}</Text>
                  <Text style={styles.recDetail}>📊 Policy: {rec.peering_policy}</Text>
                </View>
              </View>
            ))}
          </View>
        )}

        {/* Trial vs Real Data Info */}
        <View style={styles.infoCard}>
          <Text style={styles.infoTitle}>ℹ️ Trial vs Real Data</Text>
          <Text style={styles.infoText}>
            • <Text style={styles.bold}>Trial Mode</Text>: Using generated synthetic data
          </Text>
          <Text style={styles.infoText}>
            • <Text style={styles.bold}>Real Data</Text>: Replace collector.py with actual sources:
          </Text>
          <Text style={styles.infoText}>  - PeeringDB API</Text>
          <Text style={styles.infoText}>  - RouteViews Project</Text>
          <Text style={styles.infoText}>  - RIPE RIS</Text>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  scrollContent: {
    padding: 15,
  },
  header: {
    marginBottom: 20,
    paddingVertical: 10,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#333',
  },
  subtitle: {
    fontSize: 14,
    color: '#666',
    marginTop: 5,
  },
  statusCard: {
    padding: 12,
    borderRadius: 8,
    marginBottom: 15,
  },
  statusText: {
    color: '#fff',
    fontWeight: 'bold',
    fontSize: 14,
  },
  algorithmCard: {
    backgroundColor: '#fff',
    padding: 15,
    borderRadius: 8,
    marginBottom: 15,
    borderLeftWidth: 4,
    borderLeftColor: '#2196F3',
  },
  cardTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 10,
    color: '#333',
  },
  algoItem: {
    paddingVertical: 8,
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
  algoName: {
    fontWeight: '600',
    color: '#333',
    fontSize: 14,
  },
  algoType: {
    color: '#666',
    fontSize: 12,
    marginTop: 2,
  },
  inputSection: {
    backgroundColor: '#fff',
    padding: 15,
    borderRadius: 8,
    marginBottom: 15,
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    marginBottom: 8,
    color: '#333',
  },
  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    padding: 12,
    borderRadius: 8,
    marginBottom: 12,
    fontSize: 14,
  },
  button: {
    backgroundColor: '#2196F3',
    padding: 14,
    borderRadius: 8,
    alignItems: 'center',
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  buttonText: {
    color: '#fff',
    fontWeight: 'bold',
    fontSize: 16,
  },
  recommendationsSection: {
    marginBottom: 20,
  },
  recommendationCard: {
    backgroundColor: '#fff',
    padding: 12,
    marginBottom: 10,
    borderRadius: 8,
    borderLeftWidth: 4,
    borderLeftColor: '#4CAF50',
  },
  recHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  rank: {
    fontWeight: 'bold',
    fontSize: 16,
    color: '#333',
  },
  asNumber: {
    fontWeight: '600',
    fontSize: 14,
    color: '#2196F3',
    flex: 1,
    marginLeft: 10,
  },
  score: {
    backgroundColor: '#4CAF50',
    color: '#fff',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 4,
    fontSize: 12,
    fontWeight: 'bold',
  },
  recDetails: {
    marginTop: 8,
  },
  recDetail: {
    fontSize: 12,
    color: '#666',
    marginTop: 4,
  },
  infoCard: {
    backgroundColor: '#E3F2FD',
    padding: 15,
    borderRadius: 8,
    marginBottom: 20,
  },
  infoTitle: {
    fontWeight: 'bold',
    fontSize: 14,
    color: '#1976D2',
    marginBottom: 8,
  },
  infoText: {
    fontSize: 13,
    color: '#0D47A1',
    marginVertical: 4,
  },
  bold: {
    fontWeight: 'bold',
  },
});

export default PeeringApp;
