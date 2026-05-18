import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { Colors } from '@/constants/colors';

interface KpiCardProps {
  label: string;
  value: string | number;
  sub?: string;
  accent?: string;
  icon?: string;
}

export default function KpiCard({ label, value, sub, accent = Colors.primary, icon }: KpiCardProps) {
  return (
    <View style={[styles.card, { borderColor: accent + '33' }]}>
      <View style={styles.row}>
        <Text style={styles.label}>{label}</Text>
        {icon ? (
          <View style={[styles.iconBox, { backgroundColor: accent + '22' }]}>
            <Text style={styles.icon}>{icon}</Text>
          </View>
        ) : null}
      </View>
      <Text style={[styles.value, { color: accent }]}>{value}</Text>
      {sub ? <Text style={styles.sub}>{sub}</Text> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: Colors.card,
    borderRadius: 16,
    borderWidth: 1,
    padding: 16,
    flex: 1,
    minWidth: 140,
  },
  row: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 8,
  },
  label: {
    fontSize: 11,
    fontWeight: '700',
    color: Colors.textSecondary,
    textTransform: 'uppercase',
    letterSpacing: 0.5,
    flex: 1,
  },
  iconBox: {
    width: 32,
    height: 32,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
  },
  icon: { fontSize: 16 },
  value: {
    fontSize: 28,
    fontWeight: '800',
    lineHeight: 32,
  },
  sub: {
    fontSize: 11,
    color: Colors.textMuted,
    marginTop: 4,
  },
});
