import React, { useCallback, useState } from 'react';
import {
  View, Text, ScrollView, StyleSheet, RefreshControl,
  TouchableOpacity, ActivityIndicator,
} from 'react-native';
import { useFocusEffect, useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import { StatusBar } from 'expo-status-bar';
import { getDashboardStats, getEarTagAlerts, getFollowUpsDue } from '@/services/api';
import KpiCard from '@/components/KpiCard';
import { useAuth } from '@/context/AuthContext';
import { Colors } from '@/constants/colors';

interface Stats {
  total_alive: number;
  today_milk_liters: number;
  today_eggs: number;
  today_revenue_tzs: number;
  deaths_today: number;
  low_feed_count: number;
}

export default function DashboardScreen() {
  const { user } = useAuth();
  const router = useRouter();
  const [stats, setStats] = useState<Stats | null>(null);
  const [earTagAlerts, setEarTagAlerts] = useState<{ due_today: any[]; overdue: any[]; upcoming: any[] } | null>(null);
  const [followUps, setFollowUps] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const load = useCallback(async (isRefresh = false) => {
    if (!isRefresh) setLoading(true);
    try {
      const [statsRes, alertsRes, followRes] = await Promise.all([
        getDashboardStats(),
        getEarTagAlerts(),
        getFollowUpsDue(),
      ]);
      setStats(statsRes.data);
      setEarTagAlerts(alertsRes.data);
      setFollowUps(followRes.data);
    } catch (e) {
      console.warn('Dashboard load error', e);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useFocusEffect(useCallback(() => { load(); }, [load]));

  const onRefresh = () => { setRefreshing(true); load(true); };

  const greeting = () => {
    const h = new Date().getHours();
    if (h < 12) return 'Good morning';
    if (h < 17) return 'Good afternoon';
    return 'Good evening';
  };

  if (loading) {
    return (
      <SafeAreaView style={styles.safe}>
        <View style={styles.loadingCenter}>
          <ActivityIndicator color={Colors.primary} size="large" />
        </View>
      </SafeAreaView>
    );
  }

  const earTagCount = (earTagAlerts?.due_today.length ?? 0) + (earTagAlerts?.overdue.length ?? 0);

  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar style="dark" />

      {/* Header */}
      <View style={styles.header}>
        <View>
          <Text style={styles.greeting}>{greeting()},</Text>
          <Text style={styles.userName}>
            {user?.first_name || user?.username} 🌾
          </Text>
        </View>
        <View style={styles.dateBadge}>
          <Text style={styles.dateText}>
            {new Date().toLocaleDateString('en-GB', { day: '2-digit', month: 'short' })}
          </Text>
        </View>
      </View>

      <ScrollView
        style={styles.scroll}
        contentContainerStyle={styles.content}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={Colors.primary} />}
        showsVerticalScrollIndicator={false}
      >
        {/* KPI Grid */}
        {stats && (
          <>
            <Text style={styles.sectionTitle}>Today's Overview</Text>
            <View style={styles.kpiGrid}>
              <KpiCard
                label="Animals"
                value={stats.total_alive}
                sub="alive today"
                icon="🐄"
                accent={Colors.primary}
              />
              <KpiCard
                label="Milk"
                value={`${stats.today_milk_liters.toFixed(1)}L`}
                sub="collected"
                icon="🥛"
                accent={Colors.blue}
              />
            </View>
            <View style={styles.kpiGrid}>
              <KpiCard
                label="Eggs"
                value={stats.today_eggs}
                sub="collected"
                icon="🥚"
                accent={Colors.amber}
              />
              <KpiCard
                label="Revenue"
                value={`${stats.today_revenue_tzs.toLocaleString()}`}
                sub="TZS earned"
                icon="💰"
                accent={Colors.emerald}
              />
            </View>
            <View style={styles.kpiGrid}>
              <KpiCard
                label="Deaths"
                value={stats.deaths_today}
                sub="deaths today"
                icon="⚠️"
                accent={stats.deaths_today > 0 ? Colors.red : Colors.textMuted}
              />
              <KpiCard
                label="Feed"
                value={stats.low_feed_count}
                sub={stats.low_feed_count > 0 ? 'low alerts' : 'stocks ok'}
                icon="🌽"
                accent={stats.low_feed_count > 0 ? Colors.accent : Colors.textMuted}
              />
            </View>
          </>
        )}

        {/* Ear Tag Alerts */}
        {earTagCount > 0 && (
          <TouchableOpacity
            style={styles.alertCard}
            onPress={() => router.push('/(tabs)/livestock')}
          >
            <View style={styles.alertRow}>
              <Text style={styles.alertIcon}>🏷️</Text>
              <View style={{ flex: 1 }}>
                <Text style={styles.alertTitle}>Ear-Tag Alerts</Text>
                <Text style={styles.alertSub}>
                  {earTagAlerts?.due_today.length ?? 0} due today · {earTagAlerts?.overdue.length ?? 0} overdue
                </Text>
              </View>
              <Text style={styles.alertChevron}>›</Text>
            </View>
          </TouchableOpacity>
        )}

        {/* Follow-up Alerts */}
        {followUps.length > 0 && (
          <TouchableOpacity
            style={[styles.alertCard, styles.alertCardBlue]}
            onPress={() => router.push('/(tabs)/more')}
          >
            <View style={styles.alertRow}>
              <Text style={styles.alertIcon}>🏥</Text>
              <View style={{ flex: 1 }}>
                <Text style={[styles.alertTitle, { color: Colors.blue }]}>Vet Follow-ups Due</Text>
                <Text style={styles.alertSub}>{followUps.length} visit(s) need follow-up</Text>
              </View>
              <Text style={[styles.alertChevron, { color: Colors.blue }]}>›</Text>
            </View>
          </TouchableOpacity>
        )}

        {/* Upcoming ear tags */}
        {(earTagAlerts?.upcoming.length ?? 0) > 0 && (
          <View style={styles.upcomingCard}>
            <Text style={styles.upcomingTitle}>🗓️ Upcoming Ear Tags (7 days)</Text>
            {earTagAlerts!.upcoming.map((c) => (
              <Text key={c.id} style={styles.upcomingItem}>
                {c.tag_number} — tag on {c.ear_tag_due_date} ({c.ear_tag_days_remaining}d)
              </Text>
            ))}
          </View>
        )}

        {/* Quick actions */}
        <Text style={styles.sectionTitle}>Quick Actions</Text>
        <View style={styles.quickGrid}>
          {QUICK_ACTIONS.map((a) => (
            <TouchableOpacity
              key={a.label}
              style={styles.quickBtn}
              onPress={() => router.push(a.route as any)}
            >
              <Text style={styles.quickEmoji}>{a.icon}</Text>
              <Text style={styles.quickLabel}>{a.label}</Text>
            </TouchableOpacity>
          ))}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const QUICK_ACTIONS = [
  { icon: '🥛', label: 'Log Milk', route: '/(tabs)/production' },
  { icon: '🥚', label: 'Log Eggs', route: '/(tabs)/production' },
  { icon: '💰', label: 'New Sale', route: '/(tabs)/sales' },
  { icon: '🐄', label: 'Add Animal', route: '/(tabs)/livestock' },
  { icon: '📑', label: 'Expenses', route: '/(tabs)/more' },
  { icon: '🌽', label: 'Feed', route: '/(tabs)/more' },
];

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: Colors.background },
  loadingCenter: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 16,
    backgroundColor: Colors.primaryDark,
  },
  greeting: { fontSize: 13, color: '#86efac' },
  userName: { fontSize: 20, fontWeight: '800', color: Colors.white },
  dateBadge: {
    backgroundColor: 'rgba(255,255,255,0.15)',
    borderRadius: 10,
    paddingHorizontal: 10,
    paddingVertical: 6,
  },
  dateText: { color: Colors.white, fontSize: 13, fontWeight: '600' },
  scroll: { flex: 1 },
  content: { padding: 16, paddingBottom: 32 },
  sectionTitle: {
    fontSize: 14,
    fontWeight: '700',
    color: Colors.textSecondary,
    textTransform: 'uppercase',
    letterSpacing: 0.5,
    marginBottom: 10,
    marginTop: 8,
  },
  kpiGrid: { flexDirection: 'row', gap: 10, marginBottom: 10 },
  alertCard: {
    backgroundColor: '#fff7ed',
    borderWidth: 1,
    borderColor: Colors.accent + '55',
    borderRadius: 14,
    padding: 14,
    marginBottom: 10,
  },
  alertCardBlue: {
    backgroundColor: Colors.blueLight,
    borderColor: Colors.blue + '44',
  },
  alertRow: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  alertIcon: { fontSize: 24 },
  alertTitle: { fontSize: 15, fontWeight: '700', color: Colors.accent },
  alertSub: { fontSize: 12, color: Colors.textSecondary, marginTop: 2 },
  alertChevron: { fontSize: 22, color: Colors.accent, fontWeight: '300' },
  upcomingCard: {
    backgroundColor: Colors.blueLight,
    borderRadius: 12,
    padding: 14,
    marginBottom: 10,
  },
  upcomingTitle: { fontSize: 13, fontWeight: '700', color: Colors.blue, marginBottom: 8 },
  upcomingItem: { fontSize: 13, color: Colors.textSecondary, marginBottom: 4 },
  quickGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 10,
    marginBottom: 16,
  },
  quickBtn: {
    backgroundColor: Colors.white,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: Colors.border,
    paddingVertical: 14,
    paddingHorizontal: 10,
    alignItems: 'center',
    width: '30%',
    flexGrow: 1,
  },
  quickEmoji: { fontSize: 26, marginBottom: 6 },
  quickLabel: { fontSize: 11, fontWeight: '600', color: Colors.textSecondary, textAlign: 'center' },
});
