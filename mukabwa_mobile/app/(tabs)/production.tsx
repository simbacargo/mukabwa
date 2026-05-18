import React, { useCallback, useState } from 'react';
import {
  View, Text, FlatList, StyleSheet, TouchableOpacity,
  Modal, ScrollView, Alert, ActivityIndicator, RefreshControl,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useFocusEffect } from 'expo-router';
import {
  getMilkRecords, createMilkRecord, getMilkDailySummary,
  getEggRecords, createEggRecord, getLactatingCows, getAnimals,
} from '@/services/api';
import FormField from '@/components/FormField';
import EmptyState from '@/components/EmptyState';
import { Colors } from '@/constants/colors';

type Tab = 'milk' | 'eggs';

function today() {
  return new Date().toISOString().split('T')[0];
}

export default function ProductionScreen() {
  const [tab, setTab] = useState<Tab>('milk');

  return (
    <SafeAreaView style={styles.safe}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>🥛 Production</Text>
      </View>
      <View style={styles.tabs}>
        {(['milk', 'eggs'] as Tab[]).map((t) => (
          <TouchableOpacity key={t} style={[styles.tab, tab === t && styles.tabActive]} onPress={() => setTab(t)}>
            <Text style={[styles.tabText, tab === t && styles.tabTextActive]}>
              {t === 'milk' ? '🥛 Milk' : '🥚 Eggs'}
            </Text>
          </TouchableOpacity>
        ))}
      </View>
      {tab === 'milk' ? <MilkTab /> : <EggsTab />}
    </SafeAreaView>
  );
}

// ---------------------------------------------------------------------------
// Milk Tab
// ---------------------------------------------------------------------------
function MilkTab() {
  const [records, setRecords] = useState<any[]>([]);
  const [summary, setSummary] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [addModal, setAddModal] = useState(false);
  const todayStr = today();

  const load = useCallback(async (isRefresh = false) => {
    if (!isRefresh) setLoading(true);
    try {
      const [recs, sum] = await Promise.all([
        getMilkRecords({ date_from: todayStr, date_to: todayStr }),
        getMilkDailySummary(todayStr),
      ]);
      setRecords(recs.data.results ?? recs.data);
      setSummary(sum.data);
    } catch (e) { console.warn(e); }
    finally { setLoading(false); setRefreshing(false); }
  }, []);

  useFocusEffect(useCallback(() => { load(); }, [load]));
  const onRefresh = () => { setRefreshing(true); load(true); };

  return (
    <View style={{ flex: 1 }}>
      {/* Summary banner */}
      {summary && (
        <View style={styles.summaryBanner}>
          <Text style={styles.summaryLabel}>Today's Total</Text>
          <Text style={styles.summaryValue}>{parseFloat(summary.total_liters).toFixed(1)} L</Text>
          <Text style={styles.summarySub}>{summary.record_count} record{summary.record_count !== 1 ? 's' : ''}</Text>
        </View>
      )}

      <View style={styles.listHeader}>
        <Text style={styles.listHeaderText}>Today's Records</Text>
        <TouchableOpacity style={styles.addBtn} onPress={() => setAddModal(true)}>
          <Text style={styles.addBtnText}>+ Add</Text>
        </TouchableOpacity>
      </View>

      {loading ? (
        <View style={styles.loadingCenter}><ActivityIndicator color={Colors.primary} size="large" /></View>
      ) : (
        <FlatList
          data={records}
          keyExtractor={(item) => String(item.id)}
          contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 24 }}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={Colors.primary} />}
          ListEmptyComponent={<EmptyState icon="🥛" message="No milk records for today" />}
          renderItem={({ item }) => (
            <View style={styles.recordCard}>
              <View style={styles.recordRow}>
                <Text style={styles.recordCow}>{item.cow_tag}</Text>
                <Text style={styles.recordValue}>{parseFloat(item.liters).toFixed(2)} L</Text>
              </View>
              <Text style={styles.recordMeta}>{item.session_display} · {item.date}</Text>
              {item.notes ? <Text style={styles.recordNotes}>{item.notes}</Text> : null}
            </View>
          )}
        />
      )}

      <AddMilkModal visible={addModal} onClose={() => setAddModal(false)} onSaved={() => { setAddModal(false); load(); }} />
    </View>
  );
}

// ---------------------------------------------------------------------------
// Eggs Tab
// ---------------------------------------------------------------------------
function EggsTab() {
  const [records, setRecords] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [addModal, setAddModal] = useState(false);
  const todayStr = today();

  const load = useCallback(async (isRefresh = false) => {
    if (!isRefresh) setLoading(true);
    try {
      const res = await getEggRecords({ date_from: todayStr, date_to: todayStr });
      setRecords(res.data.results ?? res.data);
    } catch (e) { console.warn(e); }
    finally { setLoading(false); setRefreshing(false); }
  }, []);

  useFocusEffect(useCallback(() => { load(); }, [load]));
  const onRefresh = () => { setRefreshing(true); load(true); };

  const todayTotal = records.reduce((s: number, r: any) => s + (r.net_eggs ?? 0), 0);

  return (
    <View style={{ flex: 1 }}>
      {records.length > 0 && (
        <View style={[styles.summaryBanner, { backgroundColor: '#fffbeb' }]}>
          <Text style={styles.summaryLabel}>Today's Net Eggs</Text>
          <Text style={[styles.summaryValue, { color: Colors.amber }]}>{todayTotal}</Text>
          <Text style={styles.summarySub}>{records.length} flock{records.length !== 1 ? 's' : ''}</Text>
        </View>
      )}

      <View style={styles.listHeader}>
        <Text style={styles.listHeaderText}>Today's Records</Text>
        <TouchableOpacity style={styles.addBtn} onPress={() => setAddModal(true)}>
          <Text style={styles.addBtnText}>+ Add</Text>
        </TouchableOpacity>
      </View>

      {loading ? (
        <View style={styles.loadingCenter}><ActivityIndicator color={Colors.primary} size="large" /></View>
      ) : (
        <FlatList
          data={records}
          keyExtractor={(item) => String(item.id)}
          contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 24 }}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={Colors.primary} />}
          ListEmptyComponent={<EmptyState icon="🥚" message="No egg records for today" />}
          renderItem={({ item }) => (
            <View style={styles.recordCard}>
              <View style={styles.recordRow}>
                <Text style={styles.recordCow}>{item.flock_tag}</Text>
                <Text style={[styles.recordValue, { color: Colors.amber }]}>{item.net_eggs} eggs</Text>
              </View>
              <Text style={styles.recordMeta}>{item.eggs_collected} collected · {item.eggs_broken} broken</Text>
            </View>
          )}
        />
      )}

      <AddEggModal visible={addModal} onClose={() => setAddModal(false)} onSaved={() => { setAddModal(false); load(); }} />
    </View>
  );
}

// ---------------------------------------------------------------------------
// Add Milk Modal
// ---------------------------------------------------------------------------
function AddMilkModal({ visible, onClose, onSaved }: { visible: boolean; onClose: () => void; onSaved: () => void }) {
  const [cows, setCows] = useState<any[]>([]);
  const [form, setForm] = useState({ cow: '', session: 'AM', liters: '', notes: '' });
  const [saving, setSaving] = useState(false);
  const set = (k: string, v: string) => setForm((f) => ({ ...f, [k]: v }));

  React.useEffect(() => {
    if (visible) {
      getLactatingCows().then((r) => setCows(r.data.results ?? r.data)).catch(() => {});
    }
  }, [visible]);

  async function handleSave() {
    if (!form.cow) { Alert.alert('Error', 'Select a cow'); return; }
    if (!form.liters || parseFloat(form.liters) <= 0) { Alert.alert('Error', 'Enter valid liters'); return; }
    setSaving(true);
    try {
      await createMilkRecord({ cow: parseInt(form.cow), session: form.session, liters: parseFloat(form.liters), date: today(), notes: form.notes });
      setForm({ cow: '', session: 'AM', liters: '', notes: '' });
      onSaved();
    } catch (e: any) {
      Alert.alert('Error', JSON.stringify(e?.response?.data ?? 'Failed'));
    } finally { setSaving(false); }
  }

  return (
    <Modal visible={visible} animationType="slide" presentationStyle="pageSheet">
      <SafeAreaView style={{ flex: 1, backgroundColor: Colors.background }}>
        <View style={modalStyles.header}>
          <TouchableOpacity onPress={onClose}><Text style={modalStyles.cancel}>Cancel</Text></TouchableOpacity>
          <Text style={modalStyles.title}>Log Milk</Text>
          <TouchableOpacity onPress={handleSave} disabled={saving}>
            {saving ? <ActivityIndicator color={Colors.primary} /> : <Text style={modalStyles.save}>Save</Text>}
          </TouchableOpacity>
        </View>
        <ScrollView contentContainerStyle={{ padding: 20 }}>
          <Text style={modalStyles.label}>Cow *</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 16 }} contentContainerStyle={{ gap: 8 }}>
            {cows.map((c) => (
              <TouchableOpacity key={c.id} style={[modalStyles.seg, form.cow === String(c.id) && modalStyles.segActive]} onPress={() => set('cow', String(c.id))}>
                <Text style={[modalStyles.segText, form.cow === String(c.id) && modalStyles.segTextActive]}>{c.tag_number}{c.name ? ` (${c.name})` : ''}</Text>
              </TouchableOpacity>
            ))}
          </ScrollView>

          <Text style={modalStyles.label}>Session</Text>
          <View style={[modalStyles.segRow, { marginBottom: 16 }]}>
            {[['AM', 'Morning'], ['MD', 'Midday'], ['PM', 'Evening']].map(([v, l]) => (
              <TouchableOpacity key={v} style={[modalStyles.seg, form.session === v && modalStyles.segActive, { flex: 1 }]} onPress={() => set('session', v)}>
                <Text style={[modalStyles.segText, form.session === v && modalStyles.segTextActive]}>{l}</Text>
              </TouchableOpacity>
            ))}
          </View>

          <FormField label="Litres *" value={form.liters} onChangeText={(v) => set('liters', v)} keyboardType="decimal-pad" placeholder="e.g. 5.5" />
          <FormField label="Notes" value={form.notes} onChangeText={(v) => set('notes', v)} placeholder="Optional" multiline />
        </ScrollView>
      </SafeAreaView>
    </Modal>
  );
}

// ---------------------------------------------------------------------------
// Add Egg Modal
// ---------------------------------------------------------------------------
function AddEggModal({ visible, onClose, onSaved }: { visible: boolean; onClose: () => void; onSaved: () => void }) {
  const [flocks, setFlocks] = useState<any[]>([]);
  const [form, setForm] = useState({ flock: '', eggs_collected: '', eggs_broken: '0', notes: '' });
  const [saving, setSaving] = useState(false);
  const set = (k: string, v: string) => setForm((f) => ({ ...f, [k]: v }));

  React.useEffect(() => {
    if (visible) {
      getAnimals({ animal_type: 'CHICKEN', status: 'ALIVE' })
        .then((r) => { const d = r.data.results ?? r.data; if (!d.length) getAnimals({ animal_type: 'DUCK', status: 'ALIVE' }).then((r2) => setFlocks(r2.data.results ?? r2.data)); else setFlocks(d); })
        .catch(() => {});
    }
  }, [visible]);

  async function handleSave() {
    if (!form.flock) { Alert.alert('Error', 'Select a flock'); return; }
    if (!form.eggs_collected || parseInt(form.eggs_collected) < 0) { Alert.alert('Error', 'Enter valid count'); return; }
    setSaving(true);
    try {
      await createEggRecord({ flock: parseInt(form.flock), date: today(), eggs_collected: parseInt(form.eggs_collected), eggs_broken: parseInt(form.eggs_broken || '0'), notes: form.notes });
      setForm({ flock: '', eggs_collected: '', eggs_broken: '0', notes: '' });
      onSaved();
    } catch (e: any) {
      Alert.alert('Error', JSON.stringify(e?.response?.data ?? 'Failed'));
    } finally { setSaving(false); }
  }

  return (
    <Modal visible={visible} animationType="slide" presentationStyle="pageSheet">
      <SafeAreaView style={{ flex: 1, backgroundColor: Colors.background }}>
        <View style={modalStyles.header}>
          <TouchableOpacity onPress={onClose}><Text style={modalStyles.cancel}>Cancel</Text></TouchableOpacity>
          <Text style={modalStyles.title}>Log Eggs</Text>
          <TouchableOpacity onPress={handleSave} disabled={saving}>
            {saving ? <ActivityIndicator color={Colors.primary} /> : <Text style={modalStyles.save}>Save</Text>}
          </TouchableOpacity>
        </View>
        <ScrollView contentContainerStyle={{ padding: 20 }}>
          <Text style={modalStyles.label}>Flock *</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 16 }} contentContainerStyle={{ gap: 8 }}>
            {flocks.map((c) => (
              <TouchableOpacity key={c.id} style={[modalStyles.seg, form.flock === String(c.id) && modalStyles.segActive]} onPress={() => set('flock', String(c.id))}>
                <Text style={[modalStyles.segText, form.flock === String(c.id) && modalStyles.segTextActive]}>{c.tag_number}</Text>
              </TouchableOpacity>
            ))}
          </ScrollView>
          <FormField label="Eggs Collected *" value={form.eggs_collected} onChangeText={(v) => set('eggs_collected', v)} keyboardType="number-pad" placeholder="0" />
          <FormField label="Eggs Broken" value={form.eggs_broken} onChangeText={(v) => set('eggs_broken', v)} keyboardType="number-pad" placeholder="0" />
          <FormField label="Notes" value={form.notes} onChangeText={(v) => set('notes', v)} placeholder="Optional" multiline />
        </ScrollView>
      </SafeAreaView>
    </Modal>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: Colors.background },
  header: { backgroundColor: Colors.primaryDark, paddingHorizontal: 16, paddingVertical: 14 },
  headerTitle: { fontSize: 20, fontWeight: '800', color: Colors.white },
  tabs: { flexDirection: 'row', backgroundColor: Colors.white, borderBottomWidth: 1, borderBottomColor: Colors.border },
  tab: { flex: 1, paddingVertical: 12, alignItems: 'center', borderBottomWidth: 2, borderBottomColor: 'transparent' },
  tabActive: { borderBottomColor: Colors.primary },
  tabText: { fontSize: 15, fontWeight: '600', color: Colors.textMuted },
  tabTextActive: { color: Colors.primary },
  summaryBanner: { backgroundColor: Colors.primaryLight, paddingVertical: 14, paddingHorizontal: 20, flexDirection: 'row', alignItems: 'center', gap: 12 },
  summaryLabel: { fontSize: 12, color: Colors.textSecondary, fontWeight: '600', flex: 1 },
  summaryValue: { fontSize: 28, fontWeight: '800', color: Colors.primary },
  summarySub: { fontSize: 12, color: Colors.textSecondary, marginLeft: 4 },
  listHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', paddingHorizontal: 16, paddingVertical: 12, backgroundColor: Colors.white, borderBottomWidth: 1, borderBottomColor: Colors.border },
  listHeaderText: { fontSize: 15, fontWeight: '700', color: Colors.text },
  addBtn: { backgroundColor: Colors.primary, borderRadius: 8, paddingHorizontal: 14, paddingVertical: 7 },
  addBtnText: { color: Colors.white, fontWeight: '700', fontSize: 14 },
  loadingCenter: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  recordCard: { backgroundColor: Colors.white, borderRadius: 12, padding: 14, marginTop: 10, borderWidth: 1, borderColor: Colors.border },
  recordRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 },
  recordCow: { fontSize: 16, fontWeight: '700', color: Colors.text },
  recordValue: { fontSize: 20, fontWeight: '800', color: Colors.primary },
  recordMeta: { fontSize: 12, color: Colors.textSecondary },
  recordNotes: { fontSize: 12, color: Colors.textMuted, marginTop: 4 },
});

const modalStyles = StyleSheet.create({
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 20, paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: Colors.border, backgroundColor: Colors.white },
  title: { fontSize: 17, fontWeight: '700', color: Colors.text },
  cancel: { fontSize: 16, color: Colors.textSecondary },
  save: { fontSize: 16, fontWeight: '700', color: Colors.primary },
  label: { fontSize: 13, fontWeight: '600', color: Colors.textSecondary, marginBottom: 8 },
  segRow: { flexDirection: 'row', gap: 8 },
  seg: { borderWidth: 1, borderColor: Colors.border, borderRadius: 8, paddingHorizontal: 14, paddingVertical: 8, backgroundColor: Colors.background },
  segActive: { backgroundColor: Colors.primaryLight, borderColor: Colors.primary },
  segText: { fontSize: 13, color: Colors.textSecondary, fontWeight: '500' },
  segTextActive: { color: Colors.primary, fontWeight: '700' },
});
