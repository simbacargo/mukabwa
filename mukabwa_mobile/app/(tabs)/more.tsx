import React, { useCallback, useState } from 'react';
import {
  View, Text, FlatList, StyleSheet, TouchableOpacity,
  ScrollView, Modal, Alert, ActivityIndicator, RefreshControl,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useFocusEffect } from 'expo-router';
import {
  getExpenses, createExpense,
  getFeedStocks, createFeedConsumption,
  getStaffMembers,
  getCrops,
  getVetVisits, createVetVisit,
} from '@/services/api';
import { useAuth } from '@/context/AuthContext';
import FormField from '@/components/FormField';
import Badge from '@/components/Badge';
import EmptyState from '@/components/EmptyState';
import { Colors } from '@/constants/colors';

type Section = 'home' | 'expenses' | 'feed' | 'staff' | 'vegetables' | 'vet';

export default function MoreScreen() {
  const { user, signOut } = useAuth();
  const [section, setSection] = useState<Section>('home');

  if (section !== 'home') {
    return <SectionScreen section={section} onBack={() => setSection('home')} />;
  }

  return (
    <SafeAreaView style={styles.safe}>
      <View style={styles.header}>
        <View>
          <Text style={styles.headerLabel}>Signed in as</Text>
          <Text style={styles.headerUser}>{user?.first_name || user?.username}</Text>
        </View>
        <TouchableOpacity style={styles.signOutBtn} onPress={signOut}>
          <Text style={styles.signOutText}>Sign Out</Text>
        </TouchableOpacity>
      </View>

      <ScrollView contentContainerStyle={styles.menuList}>
        {MENU_ITEMS.map((item) => (
          <TouchableOpacity key={item.id} style={styles.menuItem} onPress={() => setSection(item.id as Section)}>
            <Text style={styles.menuIcon}>{item.icon}</Text>
            <View style={{ flex: 1 }}>
              <Text style={styles.menuLabel}>{item.label}</Text>
              <Text style={styles.menuSub}>{item.sub}</Text>
            </View>
            <Text style={styles.menuChevron}>›</Text>
          </TouchableOpacity>
        ))}
      </ScrollView>
    </SafeAreaView>
  );
}

const MENU_ITEMS = [
  { id: 'expenses', icon: '📑', label: 'Expenses', sub: 'Track all farm expenses' },
  { id: 'feed', icon: '🌽', label: 'Feed Stocks', sub: 'View levels & log consumption' },
  { id: 'staff', icon: '👨‍🌾', label: 'Staff', sub: 'Team members & salaries' },
  { id: 'vegetables', icon: '🥬', label: 'Vegetables', sub: 'Crop tracking' },
  { id: 'vet', icon: '🏥', label: 'Vet Visits', sub: 'Medical records & follow-ups' },
];

// ---------------------------------------------------------------------------
// Dynamic section renderer
// ---------------------------------------------------------------------------
function SectionScreen({ section, onBack }: { section: Section; onBack: () => void }) {
  switch (section) {
    case 'expenses': return <ExpensesSection onBack={onBack} />;
    case 'feed': return <FeedSection onBack={onBack} />;
    case 'staff': return <StaffSection onBack={onBack} />;
    case 'vegetables': return <VegetablesSection onBack={onBack} />;
    case 'vet': return <VetSection onBack={onBack} />;
    default: return null;
  }
}

// ---------------------------------------------------------------------------
// Expenses Section
// ---------------------------------------------------------------------------
function ExpensesSection({ onBack }: { onBack: () => void }) {
  const [expenses, setExpenses] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [addModal, setAddModal] = useState(false);

  const load = useCallback(async (isRefresh = false) => {
    if (!isRefresh) setLoading(true);
    try { const res = await getExpenses(); setExpenses(res.data.results ?? res.data); }
    catch (e) { console.warn(e); }
    finally { setLoading(false); setRefreshing(false); }
  }, []);

  useFocusEffect(useCallback(() => { load(); }, [load]));
  const onRefresh = () => { setRefreshing(true); load(true); };

  return (
    <SafeAreaView style={styles.safe}>
      <SectionHeader title="📑 Expenses" onBack={onBack} onAdd={() => setAddModal(true)} />
      {loading ? <LoadingView /> : (
        <FlatList
          data={expenses}
          keyExtractor={(i) => String(i.id)}
          contentContainerStyle={{ padding: 16, paddingBottom: 24 }}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={Colors.primary} />}
          ListEmptyComponent={<EmptyState icon="📑" message="No expenses yet" />}
          renderItem={({ item }) => (
            <View style={listStyles.card}>
              <View style={listStyles.top}>
                <Text style={listStyles.primary}>{item.description}</Text>
                <Text style={listStyles.amount}>{item.amount_tzs.toLocaleString()}</Text>
              </View>
              <View style={listStyles.bottom}>
                <Text style={listStyles.meta}>{item.category_display} · {item.expense_date}</Text>
                <Text style={listStyles.currency}>TZS</Text>
              </View>
            </View>
          )}
        />
      )}
      <AddExpenseModal visible={addModal} onClose={() => setAddModal(false)} onSaved={() => { setAddModal(false); load(); }} />
    </SafeAreaView>
  );
}

// ---------------------------------------------------------------------------
// Feed Section
// ---------------------------------------------------------------------------
function FeedSection({ onBack }: { onBack: () => void }) {
  const [stocks, setStocks] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [consumeModal, setConsumeModal] = useState(false);

  const load = useCallback(async (isRefresh = false) => {
    if (!isRefresh) setLoading(true);
    try { const res = await getFeedStocks(); setStocks(res.data.results ?? res.data); }
    catch (e) { console.warn(e); }
    finally { setLoading(false); setRefreshing(false); }
  }, []);

  useFocusEffect(useCallback(() => { load(); }, [load]));
  const onRefresh = () => { setRefreshing(true); load(true); };

  return (
    <SafeAreaView style={styles.safe}>
      <SectionHeader title="🌽 Feed Stocks" onBack={onBack} addLabel="Log Use" onAdd={() => setConsumeModal(true)} />
      {loading ? <LoadingView /> : (
        <FlatList
          data={stocks}
          keyExtractor={(i) => String(i.id)}
          contentContainerStyle={{ padding: 16, paddingBottom: 24 }}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={Colors.primary} />}
          ListEmptyComponent={<EmptyState icon="🌽" message="No feed stocks found" />}
          renderItem={({ item }) => (
            <View style={[listStyles.card, item.is_low && { borderColor: Colors.accent + '66', backgroundColor: '#fff7ed' }]}>
              <View style={listStyles.top}>
                <Text style={listStyles.primary}>{item.feed_name}</Text>
                <Badge label={item.status_label} variant={item.is_low ? 'orange' : 'green'} />
              </View>
              <Text style={listStyles.meta}>{item.category_display}</Text>
              <View style={listStyles.bottom}>
                <Text style={[listStyles.bigNumber, item.is_low && { color: Colors.accent }]}>
                  {parseFloat(item.quantity_on_hand).toFixed(1)} {item.unit}
                </Text>
                <Text style={listStyles.reorderNote}>Reorder at {parseFloat(item.reorder_level).toFixed(1)}</Text>
              </View>
            </View>
          )}
        />
      )}
      <LogConsumptionModal visible={consumeModal} stocks={stocks} onClose={() => setConsumeModal(false)} onSaved={() => { setConsumeModal(false); load(); }} />
    </SafeAreaView>
  );
}

// ---------------------------------------------------------------------------
// Staff Section
// ---------------------------------------------------------------------------
function StaffSection({ onBack }: { onBack: () => void }) {
  const [staff, setStaff] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const load = useCallback(async (isRefresh = false) => {
    if (!isRefresh) setLoading(true);
    try { const res = await getStaffMembers(); setStaff(res.data.results ?? res.data); }
    catch (e) { console.warn(e); }
    finally { setLoading(false); setRefreshing(false); }
  }, []);

  useFocusEffect(useCallback(() => { load(); }, [load]));
  const onRefresh = () => { setRefreshing(true); load(true); };

  return (
    <SafeAreaView style={styles.safe}>
      <SectionHeader title="👨‍🌾 Staff" onBack={onBack} />
      {loading ? <LoadingView /> : (
        <FlatList
          data={staff}
          keyExtractor={(i) => String(i.id)}
          contentContainerStyle={{ padding: 16, paddingBottom: 24 }}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={Colors.primary} />}
          ListEmptyComponent={<EmptyState icon="👨‍🌾" message="No staff members" />}
          renderItem={({ item }) => (
            <View style={listStyles.card}>
              <View style={listStyles.top}>
                <Text style={listStyles.primary}>{item.full_name}</Text>
                <Badge label={item.is_active ? 'Active' : 'Inactive'} variant={item.is_active ? 'green' : 'gray'} />
              </View>
              <Text style={listStyles.meta}>{item.department_display} · {item.job_title || item.employment_type_display}</Text>
              <Text style={[listStyles.bigNumber, { fontSize: 15 }]}>{item.salary_tzs.toLocaleString()} TZS/mo</Text>
            </View>
          )}
        />
      )}
    </SafeAreaView>
  );
}

// ---------------------------------------------------------------------------
// Vegetables Section
// ---------------------------------------------------------------------------
function VegetablesSection({ onBack }: { onBack: () => void }) {
  const [crops, setCrops] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const load = useCallback(async (isRefresh = false) => {
    if (!isRefresh) setLoading(true);
    try { const res = await getCrops(); setCrops(res.data.results ?? res.data); }
    catch (e) { console.warn(e); }
    finally { setLoading(false); setRefreshing(false); }
  }, []);

  useFocusEffect(useCallback(() => { load(); }, [load]));
  const onRefresh = () => { setRefreshing(true); load(true); };

  const STATUS_VARIANT: Record<string, any> = { GROWING: 'green', HARVESTED: 'blue', FAILED: 'red', PLANNED: 'amber' };

  return (
    <SafeAreaView style={styles.safe}>
      <SectionHeader title="🥬 Vegetables" onBack={onBack} />
      {loading ? <LoadingView /> : (
        <FlatList
          data={crops}
          keyExtractor={(i) => String(i.id)}
          contentContainerStyle={{ padding: 16, paddingBottom: 24 }}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={Colors.primary} />}
          ListEmptyComponent={<EmptyState icon="🥬" message="No crops recorded" />}
          renderItem={({ item }) => (
            <View style={listStyles.card}>
              <View style={listStyles.top}>
                <Text style={listStyles.primary}>{item.name} {item.variety ? `(${item.variety})` : ''}</Text>
                <Badge label={item.status_display} variant={STATUS_VARIANT[item.status] ?? 'gray'} />
              </View>
              <Text style={listStyles.meta}>{item.field_section}{item.area_acres ? ` · ${item.area_acres} acres` : ''}</Text>
              {item.planting_date ? <Text style={listStyles.meta}>Planted: {item.planting_date}</Text> : null}
              {item.days_to_harvest !== null && item.days_to_harvest !== undefined ? (
                <Text style={listStyles.meta}>Harvest in {item.days_to_harvest} days</Text>
              ) : null}
            </View>
          )}
        />
      )}
    </SafeAreaView>
  );
}

// ---------------------------------------------------------------------------
// Vet Section
// ---------------------------------------------------------------------------
function VetSection({ onBack }: { onBack: () => void }) {
  const [visits, setVisits] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [addModal, setAddModal] = useState(false);

  const load = useCallback(async (isRefresh = false) => {
    if (!isRefresh) setLoading(true);
    try { const res = await getVetVisits(); setVisits(res.data.results ?? res.data); }
    catch (e) { console.warn(e); }
    finally { setLoading(false); setRefreshing(false); }
  }, []);

  useFocusEffect(useCallback(() => { load(); }, [load]));
  const onRefresh = () => { setRefreshing(true); load(true); };

  return (
    <SafeAreaView style={styles.safe}>
      <SectionHeader title="🏥 Vet Visits" onBack={onBack} onAdd={() => setAddModal(true)} />
      {loading ? <LoadingView /> : (
        <FlatList
          data={visits}
          keyExtractor={(i) => String(i.id)}
          contentContainerStyle={{ padding: 16, paddingBottom: 24 }}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={Colors.primary} />}
          ListEmptyComponent={<EmptyState icon="🏥" message="No vet visits recorded" />}
          renderItem={({ item }) => (
            <View style={[listStyles.card, item.is_follow_up_due && { borderColor: Colors.red + '66', backgroundColor: Colors.redLight }]}>
              <View style={listStyles.top}>
                <Text style={listStyles.primary}>Dr. {item.doctor_name}</Text>
                {item.is_follow_up_due && <Badge label="Follow-up Due" variant="red" />}
              </View>
              <Text style={listStyles.meta}>{item.reason}</Text>
              <Text style={listStyles.meta}>{item.visit_date} · {item.total_cost_tzs.toLocaleString()} TZS</Text>
              {item.follow_up_date && <Text style={listStyles.meta}>Follow-up: {item.follow_up_date}</Text>}
            </View>
          )}
        />
      )}
      <AddVetVisitModal visible={addModal} onClose={() => setAddModal(false)} onSaved={() => { setAddModal(false); load(); }} />
    </SafeAreaView>
  );
}

// ---------------------------------------------------------------------------
// Shared section header
// ---------------------------------------------------------------------------
function SectionHeader({ title, onBack, onAdd, addLabel = '+ Add' }: { title: string; onBack: () => void; onAdd?: () => void; addLabel?: string }) {
  return (
    <View style={sectionHeaderStyles.container}>
      <TouchableOpacity onPress={onBack} style={sectionHeaderStyles.back}>
        <Text style={sectionHeaderStyles.backText}>‹ More</Text>
      </TouchableOpacity>
      <Text style={sectionHeaderStyles.title}>{title}</Text>
      {onAdd ? (
        <TouchableOpacity style={sectionHeaderStyles.addBtn} onPress={onAdd}>
          <Text style={sectionHeaderStyles.addText}>{addLabel}</Text>
        </TouchableOpacity>
      ) : <View style={{ width: 60 }} />}
    </View>
  );
}

function LoadingView() {
  return <View style={styles.loadingCenter}><ActivityIndicator color={Colors.primary} size="large" /></View>;
}

// ---------------------------------------------------------------------------
// Add Expense Modal
// ---------------------------------------------------------------------------
function AddExpenseModal({ visible, onClose, onSaved }: { visible: boolean; onClose: () => void; onSaved: () => void }) {
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({ category: 'MISC', description: '', amount_tzs: '', payment_method: 'CASH', supplier_or_payee: '', notes: '' });
  const set = (k: string, v: string) => setForm((f) => ({ ...f, [k]: v }));

  const CATEGORIES = ['SALARY', 'VET', 'FEED', 'SEEDS', 'TRANSPORT', 'UTILITIES', 'EQUIPMENT', 'REPAIRS', 'MARKETING', 'MISC'];

  async function handleSave() {
    if (!form.description || !form.amount_tzs) { Alert.alert('Error', 'Description and amount required'); return; }
    setSaving(true);
    try {
      await createExpense({ ...form, amount_tzs: parseInt(form.amount_tzs) });
      setForm({ category: 'MISC', description: '', amount_tzs: '', payment_method: 'CASH', supplier_or_payee: '', notes: '' });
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
          <Text style={modalStyles.title}>Add Expense</Text>
          <TouchableOpacity onPress={handleSave} disabled={saving}>
            {saving ? <ActivityIndicator color={Colors.primary} /> : <Text style={modalStyles.save}>Save</Text>}
          </TouchableOpacity>
        </View>
        <ScrollView contentContainerStyle={{ padding: 20 }}>
          <Text style={modalStyles.label}>Category</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 16 }} contentContainerStyle={{ gap: 8 }}>
            {CATEGORIES.map((c) => (
              <TouchableOpacity key={c} style={[modalStyles.seg, form.category === c && modalStyles.segActive]} onPress={() => set('category', c)}>
                <Text style={[modalStyles.segText, form.category === c && modalStyles.segTextActive]}>{c}</Text>
              </TouchableOpacity>
            ))}
          </ScrollView>
          <FormField label="Description *" value={form.description} onChangeText={(v) => set('description', v)} placeholder="What was this expense for?" />
          <FormField label="Amount (TZS) *" value={form.amount_tzs} onChangeText={(v) => set('amount_tzs', v)} keyboardType="number-pad" placeholder="0" />
          <Text style={modalStyles.label}>Payment Method</Text>
          <View style={[modalStyles.segRow, { marginBottom: 16 }]}>
            {['CASH', 'MOBILE', 'BANK'].map((m) => (
              <TouchableOpacity key={m} style={[modalStyles.seg, form.payment_method === m && modalStyles.segActive, { flex: 1 }]} onPress={() => set('payment_method', m)}>
                <Text style={[modalStyles.segText, form.payment_method === m && modalStyles.segTextActive]}>{m}</Text>
              </TouchableOpacity>
            ))}
          </View>
          <FormField label="Supplier / Payee" value={form.supplier_or_payee} onChangeText={(v) => set('supplier_or_payee', v)} placeholder="Optional" />
          <FormField label="Notes" value={form.notes} onChangeText={(v) => set('notes', v)} placeholder="Optional" multiline />
        </ScrollView>
      </SafeAreaView>
    </Modal>
  );
}

// ---------------------------------------------------------------------------
// Log Feed Consumption Modal
// ---------------------------------------------------------------------------
function LogConsumptionModal({ visible, stocks, onClose, onSaved }: { visible: boolean; stocks: any[]; onClose: () => void; onSaved: () => void }) {
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({ category: '', quantity_used: '', unit: 'KG', animal_group_note: '', notes: '' });
  const set = (k: string, v: string) => setForm((f) => ({ ...f, [k]: v }));

  async function handleSave() {
    if (!form.category || !form.quantity_used) { Alert.alert('Error', 'Category and quantity required'); return; }
    setSaving(true);
    try {
      await createFeedConsumption({ ...form, quantity_used: parseFloat(form.quantity_used) });
      setForm({ category: '', quantity_used: '', unit: 'KG', animal_group_note: '', notes: '' });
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
          <Text style={modalStyles.title}>Log Consumption</Text>
          <TouchableOpacity onPress={handleSave} disabled={saving}>
            {saving ? <ActivityIndicator color={Colors.primary} /> : <Text style={modalStyles.save}>Save</Text>}
          </TouchableOpacity>
        </View>
        <ScrollView contentContainerStyle={{ padding: 20 }}>
          <Text style={modalStyles.label}>Feed Category *</Text>
          <View style={[modalStyles.segRow, { marginBottom: 16 }]}>
            {stocks.map((s) => (
              <TouchableOpacity key={s.category} style={[modalStyles.seg, form.category === s.category && modalStyles.segActive]} onPress={() => { set('category', s.category); set('unit', s.unit); }}>
                <Text style={[modalStyles.segText, form.category === s.category && modalStyles.segTextActive]}>{s.category_display}</Text>
              </TouchableOpacity>
            ))}
          </View>
          <FormField label="Quantity Used *" value={form.quantity_used} onChangeText={(v) => set('quantity_used', v)} keyboardType="decimal-pad" placeholder="0" />
          <FormField label="Animal Group" value={form.animal_group_note} onChangeText={(v) => set('animal_group_note', v)} placeholder='e.g. "Pen A cows – 12 head"' />
          <FormField label="Notes" value={form.notes} onChangeText={(v) => set('notes', v)} placeholder="Optional" multiline />
        </ScrollView>
      </SafeAreaView>
    </Modal>
  );
}

// ---------------------------------------------------------------------------
// Add Vet Visit Modal
// ---------------------------------------------------------------------------
function AddVetVisitModal({ visible, onClose, onSaved }: { visible: boolean; onClose: () => void; onSaved: () => void }) {
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({ doctor_name: '', clinic_or_organisation: '', reason: '', diagnosis: '', follow_up_required: false, total_cost_tzs: '0', payment_method: 'CASH', notes: '' });
  const set = (k: string, v: any) => setForm((f) => ({ ...f, [k]: v }));

  async function handleSave() {
    if (!form.doctor_name || !form.reason) { Alert.alert('Error', 'Doctor name and reason required'); return; }
    setSaving(true);
    try {
      await createVetVisit({ ...form, total_cost_tzs: parseInt(form.total_cost_tzs || '0') });
      setForm({ doctor_name: '', clinic_or_organisation: '', reason: '', diagnosis: '', follow_up_required: false, total_cost_tzs: '0', payment_method: 'CASH', notes: '' });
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
          <Text style={modalStyles.title}>New Vet Visit</Text>
          <TouchableOpacity onPress={handleSave} disabled={saving}>
            {saving ? <ActivityIndicator color={Colors.primary} /> : <Text style={modalStyles.save}>Save</Text>}
          </TouchableOpacity>
        </View>
        <ScrollView contentContainerStyle={{ padding: 20 }}>
          <FormField label="Doctor Name *" value={form.doctor_name} onChangeText={(v) => set('doctor_name', v)} placeholder="Dr. Juma" />
          <FormField label="Clinic / Organisation" value={form.clinic_or_organisation} onChangeText={(v) => set('clinic_or_organisation', v)} placeholder="Optional" />
          <FormField label="Reason *" value={form.reason} onChangeText={(v) => set('reason', v)} placeholder="Primary reason for visit" />
          <FormField label="Diagnosis" value={form.diagnosis} onChangeText={(v) => set('diagnosis', v)} placeholder="Optional" multiline />
          <FormField label="Total Cost (TZS)" value={form.total_cost_tzs} onChangeText={(v) => set('total_cost_tzs', v)} keyboardType="number-pad" placeholder="0" />
          <Text style={modalStyles.label}>Requires Follow-up?</Text>
          <View style={[modalStyles.segRow, { marginBottom: 16 }]}>
            {([{ value: false, label: 'No' }, { value: true, label: 'Yes' }] as { value: boolean; label: string }[]).map(({ value, label }) => (
              <TouchableOpacity key={label} style={[modalStyles.seg, form.follow_up_required === value && modalStyles.segActive, { flex: 1 }]} onPress={() => set('follow_up_required', value)}>
                <Text style={[modalStyles.segText, form.follow_up_required === value && modalStyles.segTextActive]}>{label}</Text>
              </TouchableOpacity>
            ))}
          </View>
          <FormField label="Notes" value={form.notes} onChangeText={(v) => set('notes', v)} placeholder="Optional" multiline />
        </ScrollView>
      </SafeAreaView>
    </Modal>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1, backgroundColor: Colors.background },
  header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', paddingHorizontal: 20, paddingVertical: 16, backgroundColor: Colors.primaryDark },
  headerLabel: { fontSize: 11, color: '#86efac', fontWeight: '600', textTransform: 'uppercase' },
  headerUser: { fontSize: 18, fontWeight: '800', color: Colors.white },
  signOutBtn: { borderWidth: 1, borderColor: 'rgba(255,255,255,0.3)', borderRadius: 8, paddingHorizontal: 12, paddingVertical: 6 },
  signOutText: { color: Colors.white, fontSize: 13, fontWeight: '600' },
  menuList: { padding: 16, gap: 10 },
  menuItem: { flexDirection: 'row', alignItems: 'center', backgroundColor: Colors.white, borderRadius: 14, padding: 16, borderWidth: 1, borderColor: Colors.border, gap: 14 },
  menuIcon: { fontSize: 28 },
  menuLabel: { fontSize: 16, fontWeight: '700', color: Colors.text },
  menuSub: { fontSize: 12, color: Colors.textSecondary, marginTop: 2 },
  menuChevron: { fontSize: 22, color: Colors.textMuted, fontWeight: '300' },
  loadingCenter: { flex: 1, justifyContent: 'center', alignItems: 'center' },
});

const sectionHeaderStyles = StyleSheet.create({
  container: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 16, paddingVertical: 14, backgroundColor: Colors.primaryDark },
  back: { minWidth: 60 },
  backText: { color: '#86efac', fontSize: 14, fontWeight: '600' },
  title: { fontSize: 18, fontWeight: '800', color: Colors.white, flex: 1, textAlign: 'center' },
  addBtn: { backgroundColor: Colors.primary, borderRadius: 8, paddingHorizontal: 12, paddingVertical: 6 },
  addText: { color: Colors.white, fontWeight: '700', fontSize: 13 },
});

const listStyles = StyleSheet.create({
  card: { backgroundColor: Colors.white, borderRadius: 14, padding: 14, marginBottom: 10, borderWidth: 1, borderColor: Colors.border },
  top: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 6 },
  primary: { fontSize: 15, fontWeight: '700', color: Colors.text, flex: 1, marginRight: 8 },
  amount: { fontSize: 18, fontWeight: '800', color: Colors.emerald },
  currency: { fontSize: 11, color: Colors.textSecondary },
  meta: { fontSize: 12, color: Colors.textSecondary, marginBottom: 2 },
  bottom: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-end', marginTop: 4 },
  bigNumber: { fontSize: 20, fontWeight: '800', color: Colors.primary },
  reorderNote: { fontSize: 11, color: Colors.textMuted },
});

const modalStyles = StyleSheet.create({
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 20, paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: Colors.border, backgroundColor: Colors.white },
  title: { fontSize: 17, fontWeight: '700', color: Colors.text },
  cancel: { fontSize: 16, color: Colors.textSecondary },
  save: { fontSize: 16, fontWeight: '700', color: Colors.primary },
  label: { fontSize: 13, fontWeight: '600', color: Colors.textSecondary, marginBottom: 8 },
  segRow: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  seg: { borderWidth: 1, borderColor: Colors.border, borderRadius: 8, paddingHorizontal: 14, paddingVertical: 8, backgroundColor: Colors.background },
  segActive: { backgroundColor: Colors.primaryLight, borderColor: Colors.primary },
  segText: { fontSize: 13, color: Colors.textSecondary, fontWeight: '500' },
  segTextActive: { color: Colors.primary, fontWeight: '700' },
});
