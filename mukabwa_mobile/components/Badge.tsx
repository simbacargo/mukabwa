import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { Colors } from '@/constants/colors';

type Variant = 'green' | 'red' | 'amber' | 'blue' | 'gray' | 'orange';

const VARIANT_STYLES: Record<Variant, { bg: string; text: string }> = {
  green:  { bg: Colors.primaryLight, text: Colors.primary },
  red:    { bg: Colors.redLight, text: Colors.red },
  amber:  { bg: Colors.amberLight, text: Colors.amber },
  blue:   { bg: Colors.blueLight, text: Colors.blue },
  gray:   { bg: '#f1f5f9', text: Colors.textSecondary },
  orange: { bg: Colors.accentLight, text: Colors.accent },
};

interface BadgeProps {
  label: string;
  variant?: Variant;
}

export default function Badge({ label, variant = 'gray' }: BadgeProps) {
  const { bg, text } = VARIANT_STYLES[variant];
  return (
    <View style={[styles.badge, { backgroundColor: bg }]}>
      <Text style={[styles.text, { color: text }]}>{label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  badge: {
    borderRadius: 6,
    paddingHorizontal: 8,
    paddingVertical: 3,
    alignSelf: 'flex-start',
  },
  text: {
    fontSize: 11,
    fontWeight: '700',
    textTransform: 'uppercase',
    letterSpacing: 0.3,
  },
});
