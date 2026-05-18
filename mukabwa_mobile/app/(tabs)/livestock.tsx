import React, { useCallback, useState } from 'react';
import {
  View, Text, FlatList, StyleSheet, TouchableOpacity,
  TextInput, RefreshControl, Modal, ScrollView,
  Alert, ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useFocusEffect } from 'expo-router';
import { getAnimals, createAnimal } from '@/services/api';
import Badge from '@/components/Badge';
import EmptyState from '@/components/EmptyState';
import FormField from '@/components/FormField';
import { Colors } from '@/constants/colors';

const STATUS_BADGE: Record<string, any> = {
  ALIVE: 'green', SOLD: 'blue', DEAD: 'red', TRANSFERRED: 'gray',
};

const TYPE_FILTERS = [
  { label: 'All', value: '' },
  { label: '🐄 Cows', value: 'COW' },
  { label: '🐷 Pigs', value: 'PIG' },
  { label: '🐐 Goats', value: 'GOAT' },
  { label: '🐔 Chickens', value: 'CHICKEN' },
  { label: '🦆 Ducks', value: 'DUCK' },
];

export default function LivestockScreen() {
  const [animals, setAnimals] = useState<any[]>([]);
  const [search, setSearch] = useState('');
  const [typeFilter, setTypeFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [nextPage, setNextPage] = useState<string | null>(null);
  const [addModal, setAddModal] = useState(false);

  const load = useCallback(async (isRefresh = false) => {
    if (!isRefresh) setLoading(true);
    try {
      const params: Record<string, string> = {};
      if (typeFilter) params.animal_type = typeFilter;
      if (search) params.search = search;
      const res = await getAnimals(params);
      setAnimals(res.data.results ?? res.data);
      setNextPage(res.data.next ?? null);
    } catch (e) { console.warn(e); }
    finally { setLoading(false); setRefreshing(false); }
  }, [typeFilter, search]);

  useFocusEffect(useCallback(() => { load(); }, [load]));

  const onRefresh = () => { setRefreshing(true); load(true); };

  return (
    <SafeAreaView style={styles.safe}>
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.headerTitle}>🐄 Animals</Text>
        <TouchableOpacity style={styles.addBtn} onPress={() => setAddModal(true)}>
          <Text style={styles.addBtnText}>+ Add</Text>
        </TouchableOpacity>
      </View>

      {/* Search */}
      <View style={styles.searchRow}>
        <TextInput
          style={styles.searchInput}
          value={search}
          onChangeText={setSearch}
          placeholder="Search tag, name…"
          placeholderTextColor={Colors.textMuted}
          returnKeyType="search"
          onSubmitEditing={() => load()}
        />
      </View>

      {/* Type filter chips */}
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips} contentContainerStyle={{ gap: 8, paddingHorizontal: 16 }}>
        {TYPE_FILTERS.map((f) => (
          <TouchableOpacity
            key={f.value}
            style={[styles.chip, typeFilter === f.value && styles.chipActive]}
            onPress={() => setTypeFilter(f.value)}
          >
            <Text style={[styles.chipText, typeFilter === f.value && styles.chipTextActive]}>
              {f.label}
            </Text>
          </TouchableOpacity>
        ))}
      </ScrollView>

      {/* List */}
      {loading ? (
        <View style={styles.loadingCenter}>
          <ActivityIndicator color={Colors.primary} size="large" />
        </View>
      ) : (
        <FlatList
          data={animals}
          keyExtractor={(item) => String(item.id)}
          contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 24 }}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={Colors.primary} />}
          ListEmptyComponent={<EmptyState icon="🐄" message="No animals found" />}
          renderItem={({ item }) => (
            <View style={styles.card}>
              <View style={styles.cardTop}>
                <View style={{ flex: 1 }}>
                  <Text style={styles.tagNumber}>{item.tag_number}</Text>
                  {item.name ? <Text style={styles.animalName}>{item.name}</Text> : null}
                </View>
                <Badge label={item.status} variant={STATUS_BADGE[item.status] ?? 'gray'} />
              </View>
              <View style={styles.cardMeta}>
                <Text style={styles.metaText}>{item.animal_type_display}</Text>
                {item.gender ? <Text style={styles.metaDot}>·</Text> : null}
                {item.gender ? <Text style={styles.metaText}>{item.gender === 'M' ? 'Male' : 'Female'}</Text> : null}
                {item.age_display !== 'Unknown' ? <Text style={styles.metaDot}>·</Text> : null}
                {item.age_display !== 'Unknown' ? <Text style={styles.metaText}>{item.age_display}</Text> : null}
              </View>
              {item.location ? <Text style={styles.location}>📍 {item.location}</Text> : null}
              {item.is_lactating ? (
                <View style={styles.lactatingBadge}>
                  <Text style={styles.lactatingText}>🥛 Lactating</Text>
                </View>
              ) : null}
            </View>
          )}
        />
      )}

      <AddAnimalModal visible={addModal} onClose={() => setAddModal(false)} onSaved={() => { setAddModal(false); load(); }} />
    </SafeAreaView>
  );
}

// ---------------------------------------------------------------------------
// Add Animal Modal
// ---------------------------------------------------------------------------
function AddAnimalModal({ visible, onClose, onSaved }: { visible: boolean; onClose: () => void; onSaved: () => void }) {
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({
    tag_number: '', name: '', animal_type: 'COW', gender: 'F',
    breed: '', date_of_birth: '', purchase_price: '', location: '',
  });

  const set = (k: string, v: string) => setForm((f) => ({ ...f, [k]: v }));

  async function handleSave() {
    if (!form.tag_number.trim()) { Alert.alert('Error', 'Tag number is required'); return; }
    if (!form.animal_type) { Alert.alert('Error', 'Animal type is required'); return; }
    setSaving(true);
    try {
      const payload: Record<string, any> = {
        tag_number: form.tag_number.trim(),
        animal_type: form.animal_type,
        gender: form.gender,
      };
      if (form.name) payload.name = form.name;
      if (form.breed) payload.breed = form.breed;
      if (form.date_of_birth) payload.date_of_birth = form.date_of_birth;
      if (form.purchase_price) payload.purchase_price = parseInt(form.purchase_price, 10);
      if (form.location) payload.location = form.location;
      await createAnimal(payload);
      setForm({ tag_number: '', name: '', animal_type: 'COW', gender: 'F', breed: '', date_of_birth: '', purchase_price: '', location: '' });
      onSaved();
    } catch (e: any) {
      const msg = JSON.stringify(e?.response?.data ?? 'Failed to add animal');
      Alert.alert('Error', msg);
    } finally { setSaving(false); }
  }

  return (
    <Modal visible={visible} animationType="slide" presentationStyle="pageSheet">
      <SafeAreaView style={{ flex: 1, backgroundColor: Colors.background }}>
        <View style={modalStyles.header}>
          <TouchableOpacity onPress={onClose}><Text style={modalStyles.cancel}>Cancel</Text></TouchableOpacity>
          <Text style={modalStyles.title}>Add Animal</Text>
          <TouchableOpacity onPress={handleSave} disabled={saving}>
            {saving ? <ActivityIndicator color={Colors.primary} /> : <Text style={modalStyles.save}>Save</Text>}
          </TouchableOpacity>
        </View>
        <ScrollView style={{ flex: 1 }} contentContainerStyle={modalStyles.body}>
          <FormField label="Tag Number *" value={form.tag_number} onChangeText={(v) => set('tag_number', v)} placeholder="e.g. COW-001" autoCapitalize="characters" />
          <FormField label="Name (optional)" value={form.name} onChangeText={(v) => set('name', v)} placeholder="e.g. Bessie" />
          <FormField label="Breed" value={form.breed} onChangeText={(v) => set('breed', v)} placeholder="e.g. Friesian" />

          <Text style={modalStyles.label}>Animal Type</Text>
          <View style={modalStyles.segRow}>
            {['COW', 'PIG', 'GOAT', 'CHICKEN', 'DUCK'].map((t) => (
              <TouchableOpacity key={t} style={[modalStyles.seg, form.animal_type === t && modalStyles.segActive]} onPress={() => set('animal_type', t)}>
                <Text style={[modalStyles.segText, form.animal_type === t && modalStyles.segTextActive]}>{t}</Text>
              </TouchableOpacity>
            ))}
          </View>

          <Text style={modalStyles.label}>Gender</Text>
          <View style={[modalStyles.segRow, { gap: 8 }]}>
            {[['F', 'Female'], ['M', 'Male']].map(([v, l]) => (
              <TouchableOpacity key={v} style={[modalStyles.seg, form.gender === v && modalStyles.segActive, { flex: 1 }]} onPress={() => set('gender', v)}>
                <Text style={[modalStyles.segText, form.gender === v && modalStyles.segTextActive]}>{l}</Text>
              </TouchableOpacity>
            ))}
          </View>

          <FormField label="Date of Birth (YYYY-MM-DD)" value={form.date_of_birth} onChangeText={(v) => set('date_of_birth', v)} placeholder="e.g. 2024-01-15" keyboardType="numeric" />
          <FormField label="Purchase Price (TZS)" value={form.purchase_price} onChangeText={(v) => set('purchase_price', v)} keyboardType="numeric" placeholder="0" />
          <FormField label="Location / Pen" value={form.location} onChangeText={(v) => set('location', v)} placeholder="e.g. Pen A" />
        </ScrollView>
      </SafeAreaView>
    </Modal>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: Colors.background },
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 16, paddingVertical: 14, backgroundColor: Colors.primaryDark },
  headerTitle: { fontSize: 20, fontWeight: '800', color: Colors.white },
  addBtn: { backgroundColor: Colors.primary, borderRadius: 8, paddingHorizontal: 14, paddingVertical: 7 },
  addBtnText: { color: Colors.white, fontWeight: '700', fontSize: 14 },
  searchRow: { paddingHorizontal: 16, paddingVertical: 10, backgroundColor: Colors.white, borderBottomWidth: 1, borderBottomColor: Colors.border },
  searchInput: { backgroundColor: Colors.background, borderRadius: 10, borderWidth: 1, borderColor: Colors.border, paddingHorizontal: 14, paddingVertical: 9, fontSize: 15, color: Colors.text },
  chips: { backgroundColor: Colors.white, borderBottomWidth: 1, borderBottomColor: Colors.border, paddingVertical: 10 },
  chip: { paddingHorizontal: 12, paddingVertical: 6, borderRadius: 20, borderWidth: 1, borderColor: Colors.border, backgroundColor: Colors.background },
  chipActive: { backgroundColor: Colors.primaryLight, borderColor: Colors.primary },
  chipText: { fontSize: 13, color: Colors.textSecondary, fontWeight: '500' },
  chipTextActive: { color: Colors.primary, fontWeight: '700' },
  loadingCenter: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  card: { backgroundColor: Colors.white, borderRadius: 14, padding: 14, marginTop: 10, borderWidth: 1, borderColor: Colors.border },
  cardTop: { flexDirection: 'row', alignItems: 'flex-start', marginBottom: 6 },
  tagNumber: { fontSize: 17, fontWeight: '800', color: Colors.text },
  animalName: { fontSize: 13, color: Colors.textSecondary, marginTop: 1 },
  cardMeta: { flexDirection: 'row', alignItems: 'center', gap: 4, flexWrap: 'wrap' },
  metaText: { fontSize: 13, color: Colors.textSecondary },
  metaDot: { fontSize: 13, color: Colors.textMuted },
  location: { fontSize: 12, color: Colors.textMuted, marginTop: 6 },
  lactatingBadge: { marginTop: 8, alignSelf: 'flex-start', backgroundColor: Colors.blueLight, borderRadius: 6, paddingHorizontal: 8, paddingVertical: 3 },
  lactatingText: { fontSize: 11, color: Colors.blue, fontWeight: '700' },
});

const modalStyles = StyleSheet.create({
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 20, paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: Colors.border, backgroundColor: Colors.white },
  title: { fontSize: 17, fontWeight: '700', color: Colors.text },
  cancel: { fontSize: 16, color: Colors.textSecondary },
  save: { fontSize: 16, fontWeight: '700', color: Colors.primary },
  body: { padding: 20, paddingBottom: 40 },
  label: { fontSize: 13, fontWeight: '600', color: Colors.textSecondary, marginBottom: 8 },
  segRow: { flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 16 },
  seg: { borderWidth: 1, borderColor: Colors.border, borderRadius: 8, paddingHorizontal: 12, paddingVertical: 7, backgroundColor: Colors.background },
  segActive: { backgroundColor: Colors.primaryLight, borderColor: Colors.primary },
  segText: { fontSize: 13, color: Colors.textSecondary, fontWeight: '500' },
  segTextActive: { color: Colors.primary, fontWeight: '700' },
});
