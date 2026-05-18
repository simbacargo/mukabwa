import React from 'react';
import { Stack } from 'expo-router';
import { ActivityIndicator, View } from 'react-native';
import { SafeAreaProvider,SafeAreaView } from 'react-native-safe-area-context';
import { AuthProvider, useAuth } from '@/context/AuthContext';
import { Colors } from '@/constants/colors';

function RootNavigator() {
  const { isLoading } = useAuth();

  if (isLoading) {
    return (
      <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center', backgroundColor: Colors.primaryDark }}>
        <ActivityIndicator color={Colors.white} size="large" />
      </View>
    );
  }

  return (
	  <SafeAreaView style={{ flex: 1 }}>
    <Stack screenOptions={{ headerShown: false }}>
      <Stack.Screen name="login" />
      <Stack.Screen name="(tabs)" />
    </Stack>
	</SafeAreaView>
  );
}

export default function RootLayout() {
  return (
      <SafeAreaProvider>
	  <AuthProvider>
        <RootNavigator />
      </AuthProvider>
	  </SafeAreaProvider>
  );
}
