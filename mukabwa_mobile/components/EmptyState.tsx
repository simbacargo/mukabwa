import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { Colors } from '@/constants/colors';

export default function EmptyState({ icon = '📭', message }: { icon?: string; message: string }) {
  return (
    <View style={styles.container}>
      <Text style={styles.icon}>{icon}</Text>
      <Text style={styles.message}>{message}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { alignItems: 'center', paddingVertical: 60 },
  icon: { fontSize: 48, marginBottom: 12, opacity: 0.4 },
  message: { fontSize: 14, color: Colors.textMuted, textAlign: 'center' },
});
