import React, { useCallback, useState } from 'react';
import {
  View, Text, FlatList, StyleSheet, TouchableOpacity,
  Modal, ScrollView, Alert, ActivityIndicator, RefreshControl,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useFocusEffect } from 'expo-router';
import { getSales, getSale, createSale, createSaleItem } from '@/services/api';
import FormField from '@/components/FormField';
import Badge from '@/components/Badge';
import EmptyState from '@/components/EmptyState';
import { Colors } from '@/constants/colors';

const PRODUCT_TYPES = ['MILK', 'EGGS', 'VEGETABLES', 'BULL', 'PIG', 'BROILER', 'DUCK', 'GOAT', 'OTHER'];

export default function SalesScreen() {
  const [sales, setSales] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [selectedSale, setSelectedSale] = useState<any | null>(null);
  const [addModal, setAddModal] = useState(false);

  const load = useCallback(async (isRefresh = false) => {
    if (!isRefresh) setLoading(true);
    try {
      const res = await getSales();
      setSales(res.data.results ?? res.data);
    } catch (e) { console.warn(e); }
    finally { setLoading(false); setRefreshing(false); }
  }, []);

  useFocusEffect(useCallback(() => { load(); }, [load]));
  const onRefresh = () => { setRefreshing(true); load(true); };

  const todayRevenue = sales
    .filter((s) => s.sale_date === new Date().toISOString().split('T')[0])
    .reduce((acc: number, s: any) => acc + s.total_amount_tzs, 0);

  return (
    <SafeAreaView style={styles.safe}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>💰 Sales</Text>
        <TouchableOpacity style={styles.addBtn} onPress={() => setAddModal(true)}>
          <Text style={styles.addBtnText}>+ New</Text>
        </TouchableOpacity>
      </View>

      {/* Today summary */}
      <View style={styles.todayBanner}>
        <Text style={styles.todayLabel}>Today's Revenue</Text>
        <Text style={styles.todayValue}>{todayRevenue.toLocaleString()} TZS</Text>
      </View>

      {loading ? (
        <View style={styles.loadingCenter}><ActivityIndicator color={Colors.primary} size="large" /></View>
      ) : (
        <FlatList
          data={sales}
          keyExtractor={(item) => String(item.id)}
          contentContainerStyle={{ padding: 16, paddingBottom: 24 }}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={Colors.primary} />}
          ListEmptyComponent={<EmptyState icon="💰" message="No sales yet" />}
          renderItem={({ item }) => (
            <TouchableOpacity style={styles.card} onPress={() => setSelectedSale(item)}>
              <View style={styles.cardTop}>
                <View style={{ flex: 1 }}>
                  <Text style={styles.buyerName}>{item.buyer_name || 'Walk-in buyer'}</Text>
                  <Text style={styles.saleDate}>{item.sale_date}</Text>
                </View>
                <View style={{ alignItems: 'flex-end', gap: 4 }}>
                  <Text style={styles.amount}>{item.total_amount_tzs.toLocaleString()}</Text>
                  <Text style={styles.currency}>TZS</Text>
                </View>
              </View>
              <View style={styles.cardBottom}>
                <Badge label={item.is_paid ? 'Paid' : 'Pending'} variant={item.is_paid ? 'green' : 'amber'} />
                {!item.is_paid && (
                  <Text style={styles.balance}>Balance: {item.balance_due_tzs.toLocaleString()} TZS</Text>
                )}
              </View>
            </TouchableOpacity>
          )}
        />
      )}

      {/* Sale detail modal */}
      {selectedSale && (
        <SaleDetailModal
          saleId={selectedSale.id}
          onClose={() => { setSelectedSale(null); load(); }}
        />
      )}

      {/* New sale modal */}
      <NewSaleModal visible={addModal} onClose={() => setAddModal(false)} onSaved={() => { setAddModal(false); load(); }} />
    </SafeAreaView>
  );
}

// ---------------------------------------------------------------------------
// Sale Detail Modal
// ---------------------------------------------------------------------------
function SaleDetailModal({ saleId, onClose }: { saleId: number; onClose: () => void }) {
  const [sale, setSale] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [addItemModal, setAddItemModal] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    try { const res = await getSale(saleId); setSale(res.data); }
    catch (e) { console.warn(e); }
    finally { setLoading(false); }
  }, [saleId]);

  React.useEffect(() => { load(); }, [load]);

  return (
    <Modal visible animationType="slide">
      <SafeAreaView style={{ flex: 1, backgroundColor: Colors.background }}>
        <View style={detailStyles.header}>
          <TouchableOpacity onPress={onClose}><Text style={detailStyles.back}>‹ Back</Text></TouchableOpacity>
          <Text style={detailStyles.title}>Sale #{saleId}</Text>
          <TouchableOpacity style={detailStyles.addItemBtn} onPress={() => setAddItemModal(true)}>
            <Text style={detailStyles.addItemText}>+ Item</Text>
          </TouchableOpacity>
        </View>

        {loading ? (
          <View style={styles.loadingCenter}><ActivityIndicator color={Colors.primary} size="large" /></View>
        ) : sale ? (
          <ScrollView contentContainerStyle={{ padding: 16 }}>
            {/* Sale info */}
            <View style={detailStyles.infoCard}>
              <Row label="Buyer" value={sale.buyer_name || 'Walk-in'} />
              <Row label="Date" value={sale.sale_date} />
              <Row label="Payment" value={sale.payment_method} />
              <Row label="Total" value={`${sale.total_amount_tzs.toLocaleString()} TZS`} bold />
              <Row label="Received" value={`${sale.amount_received_tzs.toLocaleString()} TZS`} />
              <Row label="Balance" value={`${sale.balance_due_tzs.toLocaleString()} TZS`} accent={!sale.is_paid} />
            </View>

            {/* Items */}
            <Text style={detailStyles.sectionTitle}>Line Items</Text>
            {(sale.items ?? []).length === 0 ? (
              <EmptyState icon="🛒" message="No items yet — tap + Item to add" />
            ) : (
              (sale.items ?? []).map((item: any) => (
                <View key={item.id} style={detailStyles.itemCard}>
                  <View style={detailStyles.itemTop}>
                    <Text style={detailStyles.itemProduct}>{item.product_type_display}</Text>
                    <Text style={detailStyles.itemTotal}>{item.line_total_tzs.toLocaleString()} TZS</Text>
                  </View>
                  <Text style={detailStyles.itemDetail}>
                    {item.quantity} {item.unit} × {item.unit_price_tzs.toLocaleString()} TZS
                  </Text>
                  {item.description ? <Text style={detailStyles.itemDesc}>{item.description}</Text> : null}
                </View>
              ))
            )}
          </ScrollView>
        ) : null}

        {addItemModal && (
          <AddSaleItemModal saleId={saleId} onClose={() => setAddItemModal(false)} onSaved={() => { setAddItemModal(false); load(); }} />
        )}
      </SafeAreaView>
    </Modal>
  );
}

function Row({ label, value, bold = false, accent = false }: { label: string; value: string; bold?: boolean; accent?: boolean }) {
  return (
    <View style={detailStyles.row}>
      <Text style={detailStyles.rowLabel}>{label}</Text>
      <Text style={[detailStyles.rowValue, bold && detailStyles.rowBold, accent && { color: Colors.accent }]}>{value}</Text>
    </View>
  );
}

// ---------------------------------------------------------------------------
// New Sale Modal
// ---------------------------------------------------------------------------
function NewSaleModal({ visible, onClose, onSaved }: { visible: boolean; onClose: () => void; onSaved: () => void }) {
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({ buyer_name: '', buyer_phone: '', payment_method: 'CASH', amount_received_tzs: '0', notes: '' });
  const set = (k: string, v: string) => setForm((f) => ({ ...f, [k]: v }));

  async function handleSave() {
    setSaving(true);
    try {
      await createSale({ ...form, amount_received_tzs: parseInt(form.amount_received_tzs || '0') });
      setForm({ buyer_name: '', buyer_phone: '', payment_method: 'CASH', amount_received_tzs: '0', notes: '' });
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
          <Text style={modalStyles.title}>New Sale</Text>
          <TouchableOpacity onPress={handleSave} disabled={saving}>
            {saving ? <ActivityIndicator color={Colors.primary} /> : <Text style={modalStyles.save}>Create</Text>}
          </TouchableOpacity>
        </View>
        <ScrollView contentContainerStyle={{ padding: 20 }}>
          <FormField label="Buyer Name" value={form.buyer_name} onChangeText={(v) => set('buyer_name', v)} placeholder="Optional" />
          <FormField label="Buyer Phone" value={form.buyer_phone} onChangeText={(v) => set('buyer_phone', v)} keyboardType="phone-pad" placeholder="Optional" />
          <Text style={modalStyles.label}>Payment Method</Text>
          <View style={[modalStyles.segRow, { marginBottom: 16 }]}>
            {['CASH', 'MOBILE', 'BANK', 'CREDIT'].map((m) => (
              <TouchableOpacity key={m} style={[modalStyles.seg, form.payment_method === m && modalStyles.segActive]} onPress={() => set('payment_method', m)}>
                <Text style={[modalStyles.segText, form.payment_method === m && modalStyles.segTextActive]}>{m}</Text>
              </TouchableOpacity>
            ))}
          </View>
          <FormField label="Amount Received (TZS)" value={form.amount_received_tzs} onChangeText={(v) => set('amount_received_tzs', v)} keyboardType="number-pad" placeholder="0" />
          <FormField label="Notes" value={form.notes} onChangeText={(v) => set('notes', v)} placeholder="Optional" multiline />
        </ScrollView>
      </SafeAreaView>
    </Modal>
  );
}

// ---------------------------------------------------------------------------
// Add Sale Item Modal
// ---------------------------------------------------------------------------
function AddSaleItemModal({ saleId, onClose, onSaved }: { saleId: number; onClose: () => void; onSaved: () => void }) {
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({ product_type: 'MILK', description: '', quantity: '', unit: 'litres', unit_price_tzs: '' });
  const set = (k: string, v: string) => setForm((f) => ({ ...f, [k]: v }));

  async function handleSave() {
    if (!form.quantity || !form.unit_price_tzs) { Alert.alert('Error', 'Quantity and price required'); return; }
    setSaving(true);
    try {
      await createSaleItem({ sale: saleId, ...form, quantity: parseFloat(form.quantity), unit_price_tzs: parseInt(form.unit_price_tzs) });
      onSaved();
    } catch (e: any) {
      Alert.alert('Error', JSON.stringify(e?.response?.data ?? 'Failed'));
    } finally { setSaving(false); }
  }

  const lineTotal = (parseFloat(form.quantity || '0') * parseInt(form.unit_price_tzs || '0')).toLocaleString();

  return (
    <Modal visible animationType="slide" presentationStyle="pageSheet">
      <SafeAreaView style={{ flex: 1, backgroundColor: Colors.background }}>
        <View style={modalStyles.header}>
          <TouchableOpacity onPress={onClose}><Text style={modalStyles.cancel}>Cancel</Text></TouchableOpacity>
          <Text style={modalStyles.title}>Add Item</Text>
          <TouchableOpacity onPress={handleSave} disabled={saving}>
            {saving ? <ActivityIndicator color={Colors.primary} /> : <Text style={modalStyles.save}>Add</Text>}
          </TouchableOpacity>
        </View>
        <ScrollView contentContainerStyle={{ padding: 20 }}>
          <Text style={modalStyles.label}>Product Type</Text>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 16 }} contentContainerStyle={{ gap: 8 }}>
            {PRODUCT_TYPES.map((t) => (
              <TouchableOpacity key={t} style={[modalStyles.seg, form.product_type === t && modalStyles.segActive]} onPress={() => set('product_type', t)}>
                <Text style={[modalStyles.segText, form.product_type === t && modalStyles.segTextActive]}>{t}</Text>
              </TouchableOpacity>
            ))}
          </ScrollView>
          <FormField label="Description" value={form.description} onChangeText={(v) => set('description', v)} placeholder="Optional" />
          <FormField label="Quantity" value={form.quantity} onChangeText={(v) => set('quantity', v)} keyboardType="decimal-pad" placeholder="e.g. 10" />
          <FormField label="Unit" value={form.unit} onChangeText={(v) => set('unit', v)} placeholder="e.g. litres, kg, trays" />
          <FormField label="Unit Price (TZS)" value={form.unit_price_tzs} onChangeText={(v) => set('unit_price_tzs', v)} keyboardType="number-pad" placeholder="0" />
          {form.quantity && form.unit_price_tzs ? (
            <View style={{ backgroundColor: Colors.primaryLight, borderRadius: 10, padding: 12, marginBottom: 8 }}>
              <Text style={{ color: Colors.primary, fontWeight: '700', fontSize: 16 }}>Line Total: {lineTotal} TZS</Text>
            </View>
          ) : null}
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
  todayBanner: { backgroundColor: Colors.emeraldLight, paddingVertical: 12, paddingHorizontal: 16, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  todayLabel: { fontSize: 13, color: Colors.emerald, fontWeight: '600' },
  todayValue: { fontSize: 20, fontWeight: '800', color: Colors.emerald },
  loadingCenter: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  card: { backgroundColor: Colors.white, borderRadius: 14, padding: 14, marginBottom: 10, borderWidth: 1, borderColor: Colors.border },
  cardTop: { flexDirection: 'row', alignItems: 'flex-start', marginBottom: 8 },
  buyerName: { fontSize: 16, fontWeight: '700', color: Colors.text },
  saleDate: { fontSize: 12, color: Colors.textSecondary, marginTop: 2 },
  amount: { fontSize: 22, fontWeight: '800', color: Colors.emerald },
  currency: { fontSize: 11, color: Colors.textSecondary, textAlign: 'right' },
  cardBottom: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  balance: { fontSize: 12, color: Colors.accent, fontWeight: '600' },
});

const detailStyles = StyleSheet.create({
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 16, paddingVertical: 14, backgroundColor: Colors.white, borderBottomWidth: 1, borderBottomColor: Colors.border },
  back: { fontSize: 16, color: Colors.primary, fontWeight: '600' },
  title: { fontSize: 17, fontWeight: '700', color: Colors.text },
  addItemBtn: { backgroundColor: Colors.primary, borderRadius: 8, paddingHorizontal: 12, paddingVertical: 6 },
  addItemText: { color: Colors.white, fontWeight: '700', fontSize: 13 },
  infoCard: { backgroundColor: Colors.white, borderRadius: 14, padding: 16, marginBottom: 16, borderWidth: 1, borderColor: Colors.border },
  row: { flexDirection: 'row', justifyContent: 'space-between', paddingVertical: 6, borderBottomWidth: 1, borderBottomColor: Colors.border },
  rowLabel: { fontSize: 13, color: Colors.textSecondary },
  rowValue: { fontSize: 13, color: Colors.text },
  rowBold: { fontWeight: '700', fontSize: 15 },
  sectionTitle: { fontSize: 14, fontWeight: '700', color: Colors.textSecondary, textTransform: 'uppercase', letterSpacing: 0.5, marginBottom: 10 },
  itemCard: { backgroundColor: Colors.white, borderRadius: 12, padding: 12, marginBottom: 8, borderWidth: 1, borderColor: Colors.border },
  itemTop: { flexDirection: 'row', justifyContent: 'space-between', marginBottom: 4 },
  itemProduct: { fontSize: 15, fontWeight: '700', color: Colors.text },
  itemTotal: { fontSize: 15, fontWeight: '700', color: Colors.emerald },
  itemDetail: { fontSize: 13, color: Colors.textSecondary },
  itemDesc: { fontSize: 12, color: Colors.textMuted, marginTop: 2 },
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
