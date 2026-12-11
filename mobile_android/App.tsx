import React, { useEffect, useRef, useState } from "react";
import {
  Animated,
  Easing,
  Linking,
  StatusBar as SystemBar,
  Pressable,
  SafeAreaView,
  ScrollView,
  StyleSheet,
  Switch,
  Text,
  TextInput,
  View,
} from "react-native";
import { StatusBar } from "expo-status-bar";

import { WebView } from "react-native-webview";

const service = "https://res-sona.streamlit.app/";

type VisualMode = "calmo" | "contraste" | "noturno";
type TabKey = "acordo" | "tradutor" | "pausa";

const PALETTES = {
  calmo: {
    bg: "#F6F8F6",
    card: "#FFFFFF",
    soft: "#EAF2EE",
    mascot: "#F1F0FA",
    text: "#1D2F2D",
    muted: "#344C48",
    accent: "#174E49",
    border: "#CFE0DA",
    btnText: "#FFFFFF",
  },
  contraste: {
    bg: "#FFFFFF",
    card: "#FFFFFF",
    soft: "#F2F7F6",
    mascot: "#F4F4FF",
    text: "#0B1312",
    muted: "#1F2E2C",
    accent: "#004D40",
    border: "#0B1312",
    btnText: "#FFFFFF",
  },
  noturno: {
    bg: "#141D1C",
    card: "#1C2927",
    soft: "#243533",
    mascot: "#232536",
    text: "#E8F1EF",
    muted: "#B6C9C5",
    accent: "#6CB5A7",
    border: "#364F4B",
    btnText: "#10211F",
  },
};

const CHANNELS = [
  { id: "async_text", label: "Texto escrito e organizado" },
  { id: "visual_board", label: "Cartão visual passo a passo" },
  { id: "brief_sync", label: "Chamada curta com pauta prévia" },
];

function translateLiteral(text: string) {
  const direct = text.trim()
    .replace(/d[áê] uma olhada (?:no|na) /gi, "Revise ")
    .replace(/d[áê] um pulo (?:no|na) /gi, "Vá até ")
    .replace(/pra ontem/gi, "com prioridade")
    .replace(/antes da call/gi, "antes da reunião");
  const steps = direct.split(/(?:[.!?;\n]+|\s+e depois\s+|\s+em seguida\s+)/i)
    .map(part => part.trim()).filter(Boolean);
  const questions = [];
  if (/pra ontem|urgente|quando puder/i.test(text) && !/\d{1,2}(?:h|:\d{2})/i.test(text)) {
    questions.push("Até que dia e horário você precisa disso?");
  }
  if (/toque a mais|capricha/i.test(text)) questions.push("O que devo mudar no resultado?");
  if (/com o pessoal/i.test(text)) questions.push("Com quem devo falar?");
  return { steps, reply: questions.join(" ") };
}

export default function App() {
  const [online, setOnline] = useState(true);
  const [failed, setFailed] = useState(false);
  if (online && !failed) {
    return <SafeAreaView style={{ flex: 1, paddingTop: SystemBar.currentHeight }}>
      <WebView source={{ uri: service }} onError={() => setFailed(true)}
        onHttpError={e => { if (e.nativeEvent.url === service) setFailed(true); }}
        onShouldStartLoadWithRequest={({ url }) => {
          if (url.startsWith(service) || url === "about:blank") return true;
          if (url.startsWith("https://")) Linking.openURL(url).catch(() => setFailed(true));
          return false;
        }} />
    </SafeAreaView>;
  }
  return <SafeAreaView style={{ flex: 1, paddingTop: SystemBar.currentHeight, backgroundColor: "#fff" }}>
    {failed && <Text style={{ padding: 16, color: "#172d2a" }}>Não foi possível abrir o Ressona. Confira a conexão ou use as ferramentas locais.</Text>}
    <Pressable accessibilityRole="button" style={{ padding: 16 }} onPress={() => { setOnline(true); setFailed(false); }}>
      <Text style={{ color: "#174e49" }}>Abrir Ressona online</Text>
    </Pressable>
    {online ? <Pressable accessibilityRole="button" style={{ padding: 16 }} onPress={() => { setOnline(false); setFailed(false); }}>
      <Text style={{ color: "#174e49" }}>Usar acordo e tradutor locais</Text>
    </Pressable> : <LocalTools />}
  </SafeAreaView>;
}

function LocalTools() {
  const [mode, setMode] = useState<VisualMode>("calmo");
  const [largeFont, setLargeFont] = useState(false);
  const [gentleAnim, setGentleAnim] = useState(false);
  const [tab, setTab] = useState<TabKey>("acordo");
  const [name, setName] = useState("Você");
  const [channel, setChannel] = useState("async_text");
  const [demand, setDemand] = useState("");

  const floatAnim = useRef(new Animated.Value(0)).current;
  const p = PALETTES[mode];
  const scale = largeFont ? 1.18 : 1.0;

  useEffect(() => {
    if (!gentleAnim || mode === "contraste") {
      floatAnim.setValue(0);
      return;
    }
    const loop = Animated.loop(
      Animated.sequence([
        Animated.timing(floatAnim, {
          toValue: -5,
          duration: 2800,
          easing: Easing.inOut(Easing.ease),
          useNativeDriver: true,
        }),
        Animated.timing(floatAnim, {
          toValue: 0,
          duration: 2800,
          easing: Easing.inOut(Easing.ease),
          useNativeDriver: true,
        }),
      ])
    );
    loop.start();
    return () => loop.stop();
  }, [gentleAnim, mode, floatAnim]);

  const translated = translateLiteral(demand);
  const selectedChannelLabel =
    CHANNELS.find((c) => c.id === channel)?.label ?? CHANNELS[0].label;

  return (
    <SafeAreaView style={[styles.safe, { backgroundColor: p.bg }]}>
      <StatusBar style={mode === "noturno" ? "light" : "dark"} />
      <ScrollView contentContainerStyle={styles.container}>
        <View style={[styles.card, { backgroundColor: p.card, borderColor: p.border }]}>
          <View style={styles.heroRow}>
            <Animated.View
              style={[
                styles.ondaBadge,
                { backgroundColor: p.mascot, borderColor: p.border },
                { transform: [{ translateY: floatAnim }] },
              ]}
            >
              <Text style={{ fontSize: 32 }}>🌿</Text>
              <Text style={[styles.ondaTag, { color: p.accent }]}>Onda</Text>
            </Animated.View>
            <View style={{ flex: 1 }}>
              <Text style={[styles.title, { color: p.accent, fontSize: 24 * scale }]}>
                Ressona
              </Text>
              <Text style={[styles.subtitle, { color: p.muted, fontSize: 14 * scale }]}>
                Escolha como receber tarefas ou entenda uma mensagem.
              </Text>
            </View>
          </View>

          <View style={styles.modeRow}>
            {(["calmo", "contraste", "noturno"] as VisualMode[]).map((m) => (
              <Pressable
                key={m}
                onPress={() => setMode(m)}
                style={[
                  styles.pillBtn,
                  {
                    backgroundColor: mode === m ? p.accent : p.soft,
                    borderColor: p.border,
                  },
                ]}
              >
                <Text
                  style={{
                    color: mode === m ? p.btnText : p.text,
                    fontWeight: "600",
                    fontSize: 13 * scale,
                  }}
                >
                  {m === "calmo" ? "Calmo" : m === "contraste" ? "Contraste" : "Noturno"}
                </Text>
              </Pressable>
            ))}
          </View>

          <View style={styles.switchRow}>
            <Text style={{ color: p.text, fontSize: 14 * scale }}>Letra 120%</Text>
            <Switch value={largeFont} onValueChange={setLargeFont} />
            <Text style={{ color: p.text, fontSize: 14 * scale }}>Animação suave</Text>
            <Switch value={gentleAnim} onValueChange={setGentleAnim} />
          </View>
        </View>

        <View style={styles.tabRow}>
          {[
            { key: "acordo", label: "1. Acordo" },
            { key: "tradutor", label: "2. Tradutor" },
            { key: "pausa", label: "3. Pausa" },
          ].map((item) => (
            <Pressable
              key={item.key}
              onPress={() => setTab(item.key as TabKey)}
              style={[
                styles.tabBtn,
                {
                  backgroundColor: tab === item.key ? p.accent : p.card,
                  borderColor: p.border,
                },
              ]}
            >
              <Text
                style={{
                  color: tab === item.key ? p.btnText : p.text,
                  fontWeight: "700",
                  fontSize: 14 * scale,
                }}
              >
                {item.label}
              </Text>
            </Pressable>
          ))}
        </View>

        {tab === "acordo" && (
          <View style={[styles.card, { backgroundColor: p.card, borderColor: p.border }]}>
            <Text style={[styles.sectionTitle, { color: p.accent, fontSize: 18 * scale }]}>
              Meu acordo
            </Text>
            <Text style={[styles.label, { color: p.text, fontSize: 14 * scale }]}>
              Qual nome você quer usar?
            </Text>
            <TextInput
              value={name}
              onChangeText={setName}
              style={[
                styles.input,
                { color: p.text, borderColor: p.border, backgroundColor: p.bg, fontSize: 15 * scale },
              ]}
            />
            <Text style={[styles.label, { color: p.text, fontSize: 14 * scale }]}>
              Canal preferido para receber tarefas:
            </Text>
            {CHANNELS.map((c) => (
              <Pressable
                key={c.id}
                onPress={() => setChannel(c.id)}
                style={[
                  styles.optionBtn,
                  {
                    backgroundColor: channel === c.id ? p.soft : p.bg,
                    borderColor: channel === c.id ? p.accent : p.border,
                  },
                ]}
              >
                <Text style={{ color: p.text, fontSize: 14 * scale }}>{c.label}</Text>
              </Pressable>
            ))}
            <View style={[styles.summaryBox, { backgroundColor: p.mascot, borderColor: p.border }]}>
              <Text style={{ color: p.text, fontWeight: "700", fontSize: 14 * scale }}>
                Cartão de {name || "Você"}:
              </Text>
              <Text style={{ color: p.text, marginTop: 4, fontSize: 14 * scale }}>
                Prefiro receber tarefas via: {selectedChannelLabel}.
              </Text>
            </View>
          </View>
        )}

        {tab === "tradutor" && (
          <View style={[styles.card, { backgroundColor: p.card, borderColor: p.border }]}>
            <Text style={[styles.sectionTitle, { color: p.accent, fontSize: 18 * scale }]}>
              Tradutor Literal
            </Text>
            <TextInput
              accessibilityLabel="Mensagem que você recebeu"
              placeholder="Cole a mensagem que você recebeu"
              placeholderTextColor={p.muted}
              multiline
              value={demand}
              onChangeText={setDemand}
              style={[
                styles.input,
                {
                  minHeight: 96,
                  color: p.text,
                  borderColor: p.border,
                  backgroundColor: p.bg,
                  fontSize: 14 * scale,
                },
              ]}
            />
            {translated.steps.map((step, i) => (
              <Text key={i} style={{ color: p.text, marginTop: 6, fontSize: 14 * scale }}>
                {step}
              </Text>
            ))}
            {!!translated.reply && (
              <View style={[styles.summaryBox, { backgroundColor: p.soft, borderColor: p.border }]}>
                <Text style={{ color: p.accent, fontWeight: "700", fontSize: 14 * scale }}>
                  Pergunta para enviar
                </Text>
                <Text style={{ color: p.text, marginTop: 4, fontSize: 14 * scale }}>
                  {translated.reply}
                </Text>
              </View>
            )}
          </View>
        )}

        {tab === "pausa" && (
          <View style={[styles.card, { backgroundColor: p.mascot, borderColor: p.accent }]}>
            <Text style={[styles.sectionTitle, { color: p.accent, fontSize: 19 * scale }]}>
              Modo Pausa com a Onda
            </Text>
            <Text style={{ color: p.text, lineHeight: 22, fontSize: 15 * scale }}>
              1. Inspire devagar contando até 4.{"\n"}
              2. Segure suavemente por 4 segundos.{"\n"}
              3. Solte o ar devagar contando até 4.
            </Text>
            <View style={[styles.summaryBox, { backgroundColor: p.card, borderColor: p.border }]}>
              <Text style={{ color: p.accent, fontWeight: "700", fontSize: 14 * scale }}>
                Aviso curto para a equipe:
              </Text>
              <Text style={{ color: p.text, marginTop: 4, fontSize: 14 * scale }}>
                Estou em pausa sensorial de 10 minutos para recarregar o foco e retorno em seguida.
              </Text>
            </View>
          </View>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: { flex: 1 },
  container: { padding: 16, gap: 14 },
  card: { borderWidth: 1.5, borderRadius: 20, padding: 16, gap: 10 },
  heroRow: { flexDirection: "row", alignItems: "center", gap: 14 },
  ondaBadge: {
    width: 72,
    height: 72,
    borderRadius: 20,
    borderWidth: 1.5,
    alignItems: "center",
    justifyContent: "center",
  },
  ondaTag: { fontSize: 12, fontWeight: "700" },
  title: { fontWeight: "700" },
  subtitle: { marginTop: 2, lineHeight: 20 },
  modeRow: { flexDirection: "row", gap: 8, marginTop: 6 },
  pillBtn: {
    flex: 1,
    minHeight: 46,
    borderRadius: 14,
    borderWidth: 1,
    alignItems: "center",
    justifyContent: "center",
  },
  switchRow: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    marginTop: 4,
  },
  tabRow: { flexDirection: "row", gap: 8 },
  tabBtn: {
    flex: 1,
    minHeight: 50,
    borderRadius: 16,
    borderWidth: 1.5,
    alignItems: "center",
    justifyContent: "center",
  },
  sectionTitle: { fontWeight: "700" },
  label: { fontWeight: "600", marginTop: 4 },
  input: { borderWidth: 1.5, borderRadius: 14, padding: 12 },
  optionBtn: {
    minHeight: 50,
    borderWidth: 1.5,
    borderRadius: 14,
    paddingHorizontal: 14,
    justifyContent: "center",
  },
  summaryBox: { borderWidth: 1, borderRadius: 16, padding: 12, marginTop: 8 },
});
