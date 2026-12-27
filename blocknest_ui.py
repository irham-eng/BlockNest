# Tampilan BlockNest: akun di kiri atas, tombol Luncurkan, UI transparan
import re
J = 'ZalithLauncher/src/main/java/com/movtery/zalithlauncher/'

def edit(path, fn):
    s = open(J + path, encoding='utf-8').read()
    s = fn(s)
    open(J + path, 'w', encoding='utf-8').write(s)

def screen(s):
    # 1. buang kartu akun dari panel kanan
    a = s.index('            BackgroundCard(\n                modifier = Modifier\n                    .fillMaxWidth()\n                    .guideNode(\n                        key = GuideKeys.Main.Step.Account,')
    b = s.index('            val isRefreshing by', a)
    s = s[:a] + s[b:]
    # 3. tombol Luncurkan
    a = s.index('            ScalingIconButton(\n                modifier = Modifier.padding(end = 8.dp),')
    b = s.index('\n        }\n    }\n}\n', a)
    s = s[:a] + '''            androidx.compose.material3.Button(
                modifier = Modifier.padding(end = 8.dp),
                onClick = { onLaunchGame(null) }
            ) {
                Text(text = "Luncurkan", maxLines = 1)
            }''' + s[b:]
    if 'import androidx.compose.foundation.layout.width\n' not in s:
        s = s.replace('\nimport ', '\nimport androidx.compose.foundation.layout.width\nimport ', 1)
    return s

edit('ui/screens/content/LauncherScreen.kt', screen)

# 4. lebih transparan
def settings(s):
    old = 'intSetting("launcherBackgroundOpacity", 80,'
    assert old in s
    return s.replace(old, 'intSetting("launcherBackgroundOpacity", 55,')

edit('setting/LauncherSettings.kt', settings)

# 5. bahasa bawaan Inggris (tetap bisa diganti di pengaturan)
def language(s):
    old = 'enumSetting("launcherLanguage", AppLanguage.FOLLOW_SYSTEM)'
    assert old in s
    return s.replace(old, 'enumSetting("launcherLanguage", AppLanguage.ENGLISH)')

edit('setting/LauncherSettings.kt', language)

def apply_at_start(s):
    k = '    LaunchedEffect(Unit) {\n'
    assert k in s
    return s.replace(k, k + '        com.movtery.zalithlauncher.setting.enums.applyLanguage(LauncherSettings.launcherLanguage.getValue())\n', 1)

edit('ui/screens/content/LauncherScreen.kt', apply_at_start)

# 6. teks tambahan BlockNest ke bahasa Inggris
texts = {
    'ui/screens/main/MainScreen.kt': [('"Latar"', '"Background"')],
    'ui/screens/EmptyLoadingScreen.kt': [('"Menyiapkan game…"', '"Preparing game…"')],
    'ui/screens/content/LauncherScreen.kt': [('"Luncurkan"', '"Launch"')],
    'ui/screens/main/BlockNestServerList.kt': [
        ('Cari server…', 'Search servers…'), ('Text("Cari")', 'Text("Search")'),
        ('"Pemain online" else "Populer"', '"Players online" else "Popular"'),
        ('Gagal memuat: $it. Tekan Cari untuk mencoba lagi.', 'Failed to load: $it. Tap Search to retry.'),
        ('"Koneksi gagal"', '"Connection failed"'), ('IP disalin:', 'IP copied:'),
        ('"Salin IP"', '"Copy IP"'), ('"Sebelumnya"', '"Previous"'), ('"Berikutnya"', '"Next"'),
    ],
}
for path, pairs in texts.items():
    def translate(s, pairs=pairs):
        for old, new in pairs:
            assert old in s, old
            s = s.replace(old, new)
        return s
    edit(path, translate)

# 7. akun menggantikan tulisan "BlockNest" di bilah atas
def title(s):
    a = s.index('                if (parent == null) {\n                    if (festivals.isEmpty()) {')
    b = s.index('                } else {\n                    val titleText', a)
    s = s[:a] + '                if (parent == null) {\n                    BlockNestAccountChip(onAccountClick)\n' + s[b:]
    k = '    changeExpandedState: () -> Unit,\n) {'
    assert k in s
    s = s.replace(k, '    changeExpandedState: () -> Unit,\n    onAccountClick: () -> Unit,\n) {', 1)
    k = '                mainScreenKey = mainScreenKey,\n                inLauncherScreen = inLauncherScreen,\n'
    assert k in s
    s = s.replace(k, k + """                onAccountClick = {
                    showServers = false; showProfile = true
                },
""", 1)
    return s + """
@Composable
private fun BlockNestAccountChip(onClick: () -> Unit) {
    val current by com.movtery.zalithlauncher.game.account.AccountsManager.currentAccountFlow.collectAsStateWithLifecycle()
    val account = current
    Row(
        modifier = Modifier
            .guideNode(
                key = com.movtery.zalithlauncher.ui.guide.GuideKeys.Main.Step.Account,
                holeShape = MaterialTheme.shapes.extraLarge,
                preferSide = com.movtery.guide.GuideSide.Below
            )
            .clip(MaterialTheme.shapes.extraLarge)
            .clickable(onClick = onClick)
            .padding(horizontal = 10.dp, vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        if (account != null) {
            com.movtery.zalithlauncher.ui.screens.content.elements.PlayerFace(account = account, avatarSize = 28.dp)
        }
        Text(text = account?.username ?: "Add account", style = MaterialTheme.typography.titleSmall, maxLines = 1)
    }
}
"""

def title_imports(s):
    s = title(s)
    for name in ('androidx.lifecycle.compose.collectAsStateWithLifecycle', 'com.movtery.guide.guideNode'):
        if 'import %s\n' % name not in s:
            s = s.replace('\nimport ', '\nimport %s\nimport ' % name, 1)
    return s

edit('ui/screens/main/MainScreen.kt', title_imports)

# 8. sudut kartu versi dibuat bulat
def corners(s):
    for pos, shape in (('BottomStart', 'topStart = 28.dp, topEnd = 4.dp, bottomEnd = 4.dp, bottomStart = 28.dp'),
                       ('BottomEnd', 'topStart = 4.dp, topEnd = 28.dp, bottomEnd = 28.dp, bottomStart = 4.dp')):
        old = 'rememberSettingsCardShape(CardPosition.%s)' % pos
        assert old in s
        s = s.replace(old, 'androidx.compose.foundation.shape.RoundedCornerShape(%s)' % shape)
    s, n = re.subn(r'val bottomShape = [^\n]+', 'val bottomShape = MaterialTheme.shapes.extraLarge', s)
    assert n == 1, n
    return s

edit('ui/screens/content/LauncherScreen.kt', corners)

# 9. kotak pencarian server lebih ringkas
def search(s):
    s, n = re.subn(r'Modifier\.weight\(1f\),(\n *singleLine)', r'Modifier.weight(1f).height(52.dp),\1', s)
    assert n == 1, n
    for old, new in (('Spacer(Modifier.height(8.dp))', 'Spacer(Modifier.height(4.dp))'),
                     ('padding(10.dp)', 'padding(horizontal = 10.dp, vertical = 6.dp)')):
        assert old in s, old
        s = s.replace(old, new)
    return s

edit('ui/screens/main/BlockNestServerList.kt', search)

# 10. tombol About mengarah ke BlockNest, matikan cek update milik Zalith
def about(s):
    for old, new in (('onClick = checkUpdate\n', 'onClick = { openLink("https://github.com/irham-eng/BlockNest/releases/latest") }\n'),
                     ('openLink(URL_PROJECT) }', 'openLink("https://github.com/irham-eng/BlockNest") }')):
        assert old in s, old
        s = s.replace(old, new)
    return s

edit('ui/screens/content/settings/AboutInfoScreen.kt', about)

def no_auto_update(s):
    old = 'launcherUpgradeViewModel.checkOnAppStart()'
    assert old in s
    return s.replace(old, 'Unit')

edit('ui/activities/MainActivity.kt', no_auto_update)

# 11. Profile, Kode Teman, dan favorit server (semua tersimpan di HP)
PKG = 'ui/screens/main/'
# Isi dua nilai ini dari proyek Firebase milikmu
FIREBASE_DB_URL = 'https://blocknest-launcher-default-rtdb.asia-southeast1.firebasedatabase.app'   # contoh: https://nama-proyek-default-rtdb.firebaseio.com
FIREBASE_API_KEY = 'AIzaSyCLFHG02fm_AvUesNcPAsYaX1epSmkQz8Q'  # Web API Key di Project settings

# ikon orang untuk tombol Profile
open('ZalithLauncher/src/main/res/drawable/ic_bn_person.xml', 'w', encoding='utf-8').write(
    '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" '
    'android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFFFF" '
    'android:pathData="M12,12a4,4 0,1 0,0 -8a4,4 0,0 0,0 8zM12,14c-2.7,0 -8,1.3 -8,4v2h16v-2c0,-2.7 -5.3,-4 -8,-4z"/></vector>')

kt = '''package com.movtery.zalithlauncher.ui.screens.main

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.widget.Toast
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.movtery.zalithlauncher.game.account.AccountsManager
import com.movtery.zalithlauncher.game.account.Account
import com.movtery.zalithlauncher.game.version.installed.VersionsManager
import android.content.Intent
import androidx.compose.animation.core.*
import androidx.compose.foundation.Canvas
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.unit.Dp
import kotlinx.coroutines.delay
import com.movtery.zalithlauncher.game.account.wardrobe.skin.AccountSkinStore
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.util.Base64
import androidx.compose.foundation.Image
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.asImageBitmap
import com.movtery.zalithlauncher.ui.screens.content.BlockNestModel
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.security.SecureRandom

private const val DB = "__DB__"
private const val KEY = "__KEY__"
private val online get() = DB.isNotBlank() && KEY.isNotBlank()

private fun http(method: String, url: String, body: String? = null, type: String = "application/json"): String {
    val c = URL(url).openConnection() as HttpURLConnection
    c.connectTimeout = 15000
    c.readTimeout = 15000
    c.requestMethod = method
    try {
        if (body != null) {
            c.doOutput = true
            c.setRequestProperty("Content-Type", type)
            c.outputStream.use { it.write(body.toByteArray()) }
        }
        if (c.responseCode !in 200..299) error("HTTP " + c.responseCode)
        return c.inputStream.bufferedReader().use { it.readText() }
    } finally {
        c.disconnect()
    }
}

private data class Friend(val first: String, val second: String, val third: String, val skin: String, val time: Long)

// wajah karakter dari file skin: kepala (8,8) ditumpuk lapisan topi (40,8)
private fun faceOf(skin: String): Bitmap? = runCatching {
    val bytes = Base64.decode(skin, Base64.DEFAULT)
    val full = BitmapFactory.decodeByteArray(bytes, 0, bytes.size)!!
    val u = full.width / 64
    val face = Bitmap.createBitmap(8 * u, 8 * u, Bitmap.Config.ARGB_8888)
    val canvas = android.graphics.Canvas(face)
    canvas.drawBitmap(Bitmap.createBitmap(full, 8 * u, 8 * u, 8 * u, 8 * u), 0f, 0f, null)
    canvas.drawBitmap(Bitmap.createBitmap(full, 40 * u, 8 * u, 8 * u, 8 * u), 0f, 0f, null)
    face
}.getOrNull()

private fun newCode(): String {
    val chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    val random = SecureRandom()
    val s = (1..8).map { chars[random.nextInt(chars.length)] }.joinToString("")
    return s.take(4) + "-" + s.drop(4)
}

// login anonim, lalu simpan nama dan IP di bawah kode milik sendiri
@Synchronized
private fun publish(context: Context, name: String, ip: String, bio: String, skin: String): String {
    val prefs = context.getSharedPreferences("blocknest", Context.MODE_PRIVATE)
    var refresh = prefs.getString("refresh", null)
    val token: String
    val uid: String
    if (refresh == null) {
        val r = JSONObject(http("POST", "https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=" + KEY, JSONObject().put("returnSecureToken", true).toString()))
        token = r.getString("idToken")
        uid = r.getString("localId")
        refresh = r.getString("refreshToken")
    } else {
        val r = JSONObject(http("POST", "https://securetoken.googleapis.com/v1/token?key=" + KEY, "grant_type=refresh_token&refresh_token=" + refresh, "application/x-www-form-urlencoded"))
        token = r.getString("id_token")
        uid = r.getString("user_id")
        refresh = r.getString("refresh_token")
    }
    prefs.edit().putString("refresh", refresh).apply()
    val code = prefs.getString("code", null) ?: newCode()
    http("PUT", DB.trimEnd('/') + "/u/" + code + ".json?auth=" + token, JSONObject().put("o", uid).put("n", name).put("ip", ip).put("b", bio).put("s", skin).put("t", System.currentTimeMillis()).toString())
    prefs.edit().putString("code", code).apply()
    return code
}

private fun lookup(code: String): Friend? {
    val text = http("GET", DB.trimEnd('/') + "/u/" + code + ".json")
    if (text.trim() == "null") return null
    val o = JSONObject(text)
    return Friend(o.optString("n"), o.optString("ip"), o.optString("b"), o.optString("s"), o.optLong("t"))
}

private fun copyText(context: Context, text: String) {
    val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
    clipboard.setPrimaryClip(ClipData.newPlainText("BlockNest", text))
    Toast.makeText(context, "Copied", Toast.LENGTH_SHORT).show()
}

// kirim data diri ke database (nama, bio, server, skin, waktu aktif)
private suspend fun syncMe(context: Context, account: Account?, name: String): String = withContext(Dispatchers.IO) {
    val prefs = context.getSharedPreferences("blocknest", Context.MODE_PRIVATE)
    val bytes = account?.let { runCatching { AccountSkinStore.currentSkin(it)?.bytes }.getOrNull() }
    val skin = bytes?.takeIf { it.size < 30000 }?.let { Base64.encodeToString(it, Base64.NO_WRAP) } ?: ""
    publish(context, name, prefs.getString("myIp", "") ?: "", prefs.getString("bio", "") ?: "", skin)
}

private fun statusText(t: Long): String {
    if (t <= 0L) return "Offline"
    val min = (System.currentTimeMillis() - t) / 60000
    return when {
        min < 5 -> "Online"
        min < 60 -> "" + min + " min ago"
        min < 1440 -> "" + (min / 60) + " hours ago"
        else -> "" + (min / 1440) + " days ago"
    }
}

// animasi masuk: meluncur dan memudar
@Composable
private fun Appear(delayMs: Int, fromX: Float, modifier: Modifier = Modifier, content: @Composable () -> Unit) {
    var shown by remember { mutableStateOf(false) }
    LaunchedEffect(Unit) { shown = true }
    val p by animateFloatAsState(if (shown) 1f else 0f, tween(400, delayMillis = delayMs), label = "appear")
    Box(modifier = modifier.graphicsLayer { translationX = (1f - p) * fromX * density; alpha = p }) { content() }
}

@Composable
private fun pulse(ms: Int): Float {
    val t = rememberInfiniteTransition(label = "pulse")
    val v by t.animateFloat(0f, 1f, infiniteRepeatable(tween(ms), RepeatMode.Reverse), label = "v")
    return v
}

@Composable
private fun FaceBox(skin: String, name: String, size: Dp) {
    Surface(modifier = Modifier.size(size), color = Color(0xFF3B3F66), contentColor = Color.White, shape = RoundedCornerShape(8.dp)) {
        Box(contentAlignment = Alignment.Center) {
            val face = remember(skin) { faceOf(skin) }
            if (face != null) Image(bitmap = face.asImageBitmap(), contentDescription = null, filterQuality = FilterQuality.None, modifier = Modifier.fillMaxSize())
            else Text(name.take(1).uppercase(), style = MaterialTheme.typography.titleMedium)
        }
    }
}

@Composable
private fun PillButton(text: String, modifier: Modifier = Modifier, primary: Boolean = false, enabled: Boolean = true, onClick: () -> Unit) {
    Button(
        onClick = onClick,
        enabled = enabled,
        modifier = modifier,
        shape = RoundedCornerShape(12.dp),
        colors = ButtonDefaults.buttonColors(containerColor = if (primary) Color(0xFF5FE1F5) else Color(0x33FFFFFF), contentColor = if (primary) Color(0xFF06283D) else Color.White)
    ) { Text(text) }
}

@Composable
private fun Label(text: String) {
    Text(text, style = MaterialTheme.typography.labelSmall, color = Color(0xFF8FA0C8))
}

@Composable
private fun Stat(value: String, label: String, modifier: Modifier) {
    Surface(modifier = modifier, color = Color(0x22FFFFFF), contentColor = Color.White, shape = RoundedCornerShape(10.dp)) {
        Column(modifier = Modifier.padding(8.dp)) {
            Text(value, style = MaterialTheme.typography.titleSmall, maxLines = 1)
            Label(label)
        }
    }
}

@Composable
fun BlockNestProfile(onSwitchAccount: () -> Unit, onClose: () -> Unit, modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val prefs = remember { context.getSharedPreferences("blocknest", Context.MODE_PRIVATE) }
    val current by AccountsManager.currentAccountFlow.collectAsStateWithLifecycle()
    val account = current
    val name = account?.username ?: "Player"
    var bio by remember { mutableStateOf(prefs.getString("bio", "") ?: "") }
    var myIp by remember { mutableStateOf(prefs.getString("myIp", "") ?: "") }
    var myCode by remember { mutableStateOf(prefs.getString("code", "") ?: "") }
    var status by remember { mutableStateOf(if (online) "" else "Online friends are not set up yet") }
    var editing by remember { mutableStateOf(false) }
    var typed by remember { mutableIntStateOf(0) }
    val friendCount = remember { prefs.getStringSet("friendCodes", emptySet())?.size ?: 0 }
    val lastPlayed = remember { VersionsManager.currentVersion.value?.getVersionName() ?: "-" }
    val skin = remember(account) { account?.let { runCatching { AccountSkinStore.currentSkin(it)?.bytes }.getOrNull() }?.let { Base64.encodeToString(it, Base64.NO_WRAP) } ?: "" }

    LaunchedEffect(account, myIp, bio) {
        if (online) runCatching { syncMe(context, account, name) }
            .onSuccess { myCode = it; status = "" }
            .onFailure { status = "Connection failed" }
    }
    LaunchedEffect(myCode) {
        typed = 0
        while (typed < myCode.length) { delay(70); typed++ }
    }

    Dialog(onDismissRequest = onClose, properties = DialogProperties(usePlatformDefaultWidth = false, decorFitsSystemWindows = false)) {
        Surface(modifier = Modifier.fillMaxSize(), color = Color(0xD90E0824), contentColor = Color.White) {
            Row(modifier = Modifier.fillMaxSize().padding(12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Column(modifier = Modifier.width(160.dp).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Appear(0, -180f) { Text("PROFILE", style = MaterialTheme.typography.titleLarge) }
                    Appear(80, -180f) { PillButton("Overview", Modifier.fillMaxWidth(), primary = true) {} }
                    Appear(160, -180f) { PillButton("Edit profile", Modifier.fillMaxWidth()) { editing = true } }
                    Appear(240, -180f) { PillButton("Change skin", Modifier.fillMaxWidth()) { onSwitchAccount() } }
                    Appear(320, -180f) { PillButton("Switch account", Modifier.fillMaxWidth()) { onSwitchAccount() } }
                }
                Box(modifier = Modifier.weight(1f).fillMaxHeight()) {
                    val ring = pulse(1400)
                    Canvas(modifier = Modifier.align(Alignment.BottomCenter).width(200.dp).height(44.dp)) {
                        drawOval(Color(0xFF5FE1F5).copy(alpha = 0.25f + 0.25f * ring))
                        val w = size.width * (0.7f + 0.3f * ring)
                        val h = size.height * (0.7f + 0.3f * ring)
                        drawOval(Color(0xFF5FE1F5).copy(alpha = 1f - 0.6f * ring), Offset((size.width - w) / 2, (size.height - h) / 2), Size(w, h), style = Stroke(width = 2.dp.toPx()))
                    }
                    val bob = pulse(1200)
                    BlockNestModel(modifier = Modifier.fillMaxSize().padding(bottom = 20.dp).graphicsLayer { translationY = (bob - 0.5f) * 6.dp.toPx() })
                }
                Appear(150, 300f, Modifier.width(270.dp).fillMaxHeight()) {
                    Surface(modifier = Modifier.fillMaxSize(), color = Color(0xE610142C), contentColor = Color.White, shape = RoundedCornerShape(20.dp)) {
                        Column(modifier = Modifier.verticalScroll(rememberScrollState()).padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                                FaceBox(skin, name, 48.dp)
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(name, style = MaterialTheme.typography.titleMedium, maxLines = 1)
                                    Text(bio.ifBlank { "No bio" }, style = MaterialTheme.typography.bodySmall)
                                }
                                TextButton(onClick = onClose) { Text("✕", color = Color.White, style = MaterialTheme.typography.titleLarge) }
                            }
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                Stat("" + friendCount, "Friends", Modifier.weight(1f))
                                Stat(lastPlayed, "Last played", Modifier.weight(1f))
                            }
                            Surface(modifier = Modifier.fillMaxWidth(), color = Color(0x225FE1F5), contentColor = Color.White, shape = RoundedCornerShape(12.dp)) {
                                Column(modifier = Modifier.padding(10.dp)) {
                                    Label("FRIEND CODE")
                                    Text(myCode.take(typed).ifBlank { "-" }, style = MaterialTheme.typography.headlineSmall)
                                }
                            }
                            Column {
                                Label("MY SERVER")
                                Text(myIp.ifBlank { "not set" })
                            }
                            if (status.isNotBlank()) Text(status, color = Color(0xFFFACC15), style = MaterialTheme.typography.bodySmall)
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                PillButton("Copy code", Modifier.weight(1f), primary = true, enabled = myCode.isNotBlank()) { copyText(context, myCode) }
                                PillButton("Share", enabled = myCode.isNotBlank()) {
                                    val send = Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, "Add me on BlockNest: " + myCode)
                                    context.startActivity(Intent.createChooser(send, "Share"))
                                }
                            }
                        }
                    }
                }
            }
        }

        if (editing) {
            var newBio by remember { mutableStateOf(bio) }
            var newIp by remember { mutableStateOf(myIp) }
            AlertDialog(
                onDismissRequest = { editing = false },
                title = { Text("Edit profile") },
                text = {
                    Column(modifier = Modifier.verticalScroll(rememberScrollState())) {
                        OutlinedTextField(value = newBio, onValueChange = { newBio = it.take(80) }, label = { Text("Bio") }, singleLine = true)
                        OutlinedTextField(value = newIp, onValueChange = { newIp = it.trim().take(100) }, label = { Text("My server IP") }, singleLine = true)
                    }
                },
                confirmButton = {
                    Button(onClick = {
                        prefs.edit().putString("bio", newBio).putString("myIp", newIp).apply()
                        bio = newBio; myIp = newIp; editing = false
                    }) { Text("Save") }
                }
            )
        }
    }
}

// panel teman di halaman utama, meluncur dari kanan
@Composable
fun BlockNestFriends(modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val prefs = remember { context.getSharedPreferences("blocknest", Context.MODE_PRIVATE) }
    val current by AccountsManager.currentAccountFlow.collectAsStateWithLifecycle()
    var open by remember { mutableStateOf(false) }
    var codes by remember { mutableStateOf(prefs.getStringSet("friendCodes", emptySet())?.toSet() ?: emptySet()) }
    var friends by remember { mutableStateOf(mapOf<String, Friend>()) }
    var search by remember { mutableStateOf("") }
    var adding by remember { mutableStateOf(false) }
    var viewing by remember { mutableStateOf<String?>(null) }

    // tanda masih aktif, hanya kalau sudah punya kode
    LaunchedEffect(current) {
        while (online && prefs.getString("code", null) != null) {
            runCatching { syncMe(context, current, current?.username ?: "Player") }
            delay(120000)
        }
    }
    LaunchedEffect(codes, open) {
        while (online && open) {
            codes.forEach { code ->
                runCatching { withContext(Dispatchers.IO) { lookup(code) } }
                    .onSuccess { if (it != null) friends = friends + (code to it) }
            }
            delay(60000)
        }
    }
    fun saveCodes(set: Set<String>) {
        codes = set
        prefs.edit().putStringSet("friendCodes", set).apply()
    }

    val slide by animateFloatAsState(if (open) 1f else 0f, tween(350), label = "slide")
    Box(modifier = modifier) {
        Row(modifier = Modifier.align(Alignment.CenterEnd).fillMaxHeight().graphicsLayer { translationX = (1f - slide) * 250.dp.toPx() }) {
            Surface(onClick = { open = !open; viewing = null }, modifier = Modifier.align(Alignment.CenterVertically), color = Color(0xCC0C1026), contentColor = Color.White, shape = RoundedCornerShape(topStart = 12.dp, bottomStart = 12.dp)) {
                Text(if (open) "›" else "‹", modifier = Modifier.padding(horizontal = 14.dp, vertical = 10.dp), style = MaterialTheme.typography.titleLarge)
            }
            Surface(modifier = Modifier.width(250.dp).fillMaxHeight(), color = Color(0xCC0C1026), contentColor = Color.White, shape = RoundedCornerShape(18.dp)) {
                if (open || slide > 0f) Column(modifier = Modifier.padding(10.dp).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        val onlineCount = codes.count { statusText(friends[it]?.time ?: 0L) == "Online" }
                        Column(modifier = Modifier.weight(1f)) {
                            Text("Friends", style = MaterialTheme.typography.titleMedium)
                            Label("" + onlineCount + "/" + codes.size + " online")
                        }
                        PillButton("+ Add", primary = true, enabled = online) { adding = true }
                    }
                    OutlinedTextField(value = search, onValueChange = { search = it }, placeholder = { Text("Search friend…") }, singleLine = true, modifier = Modifier.fillMaxWidth())
                    if (codes.isEmpty()) Text("No friends yet.", color = Color(0xFFAAB1C5))
                    val dot = pulse(900)
                    codes.sorted().filter { (friends[it]?.first ?: it).contains(search, ignoreCase = true) }.forEachIndexed { index, code ->
                        val friend = friends[code]
                        val state = statusText(friend?.time ?: 0L)
                        key(code) {
                            Appear(index * 110, 220f) {
                                Surface(onClick = { viewing = code }, modifier = Modifier.fillMaxWidth(), color = if (viewing == code) Color(0x445FE1F5) else Color(0x18FFFFFF), contentColor = Color.White, shape = RoundedCornerShape(12.dp)) {
                                    Row(modifier = Modifier.padding(8.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                                        FaceBox(friend?.skin ?: "", friend?.first ?: code, 36.dp)
                                        Column {
                                            Text(friend?.first ?: code, maxLines = 1)
                                            Text("● " + state, style = MaterialTheme.typography.labelSmall, color = if (state == "Online") Color(0xFF4ADE80).copy(alpha = 0.6f + 0.4f * dot) else Color(0xFF8A91A8))
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }

        viewing?.let { code ->
            val friend = friends[code]
            key(code) {
                Appear(0, 60f, Modifier.align(Alignment.Center)) {
                    Surface(modifier = Modifier.width(220.dp), color = Color(0xF20C1026), contentColor = Color.White, shape = RoundedCornerShape(16.dp)) {
                        Column(modifier = Modifier.verticalScroll(rememberScrollState()).padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                FaceBox(friend?.skin ?: "", friend?.first ?: code, 40.dp)
                                Text(friend?.first ?: code, modifier = Modifier.weight(1f), maxLines = 1)
                                TextButton(onClick = { viewing = null }) { Text("✕", color = Color.White) }
                            }
                            Text(friend?.third?.ifBlank { "No bio" } ?: "Not loaded", style = MaterialTheme.typography.bodySmall)
                            Label("SERVER")
                            Text(friend?.second?.ifBlank { "not set" } ?: "-")
                            PillButton("Copy IP", Modifier.fillMaxWidth(), primary = true, enabled = !friend?.second.isNullOrBlank()) { copyText(context, friend?.second ?: "") }
                            PillButton("Remove friend", Modifier.fillMaxWidth()) { saveCodes(codes - code); viewing = null }
                        }
                    }
                }
            }
        }
    }

    if (adding) {
        var input by remember { mutableStateOf("") }
        AlertDialog(
            onDismissRequest = { adding = false },
            title = { Text("Add friend") },
            text = { OutlinedTextField(value = input, onValueChange = { input = it.take(9) }, label = { Text("Friend code") }, singleLine = true) },
            confirmButton = {
                Button(onClick = {
                    val raw = input.uppercase().filter { it.isLetterOrDigit() }
                    if (raw.length == 8) {
                        val code = raw.take(4) + "-" + raw.drop(4)
                        scope.launch {
                            val found = runCatching { withContext(Dispatchers.IO) { lookup(code) } }
                            if (found.getOrNull() != null) { saveCodes(codes + code); adding = false }
                            else Toast.makeText(context, if (found.isFailure) "Connection failed" else "Code not found", Toast.LENGTH_SHORT).show()
                        }
                    } else Toast.makeText(context, "Code has 8 characters", Toast.LENGTH_SHORT).show()
                }) { Text("Add") }
            }
        )
    }
}
'''
open(J + PKG + 'BlockNestProfile.kt', 'w', encoding='utf-8').write(kt.replace('__DB__', FIREBASE_DB_URL).replace('__KEY__', FIREBASE_API_KEY))

def dock(s):
    k = 'var showServers by remember { mutableStateOf(false) }\n'
    assert k in s
    s = s.replace(k, k + '    var showProfile by remember { mutableStateOf(false) }\n    androidx.activity.compose.BackHandler(enabled = showProfile) { showProfile = false }\n', 1)
    s = s.replace('showServers = false\n', 'showServers = false; showProfile = false\n')
    s = s.replace('showServers = true\n', 'showServers = true; showProfile = false\n')
    s = s.replace('inLauncherScreen && !showServers', 'inLauncherScreen && !showServers && !showProfile')
    k = 'if (showServers) BlockNestServerList(Modifier.fillMaxSize())\n'
    assert k in s
    s = s.replace(k, k + '''                if (showProfile) BlockNestProfile(
                    onClose = { showProfile = false },
                    onSwitchAccount = {
                        showProfile = false
                        screenBackStackModel.mainScreen.navigateTo(
                            screenKey = NestedNavKey.AccountManager(com.movtery.zalithlauncher.ui.screens.content.FirstLoginMenu.NONE),
                            useClassEquality = true
                        )
                    },
                    modifier = Modifier.fillMaxSize()
                )
''', 1)
    return s

edit(PKG + 'MainScreen.kt', dock)

# favorit: bintang di daftar server, favorit muncul paling atas
def favorites(s):
    s, n = re.subn(r'( *)items\(servers\) \{ server ->\n', lambda m: m[1] + 'items((if (page == 0 && query.isBlank()) favs.map { val p = it.split("|"); BnServer(p[0], "Favorite", null, p[1], null) } else emptyList<BnServer>()).let { top -> top + servers.filterNot { s -> top.any { it.address == s.address } } }) { server ->\n', s)
    assert n == 1, n
    s, n = re.subn(r'( *)Button\(onClick = \{\n( *)val clipboard', lambda m: m[1] + '''TextButton(onClick = {
val entry = server.name.replace("|", "") + "|" + server.address
val old = favs.filterNot { it.substringAfter("|") == server.address }.toSet()
favs = if (old.size == favs.size) old + entry else old
prefs.edit().putStringSet("favs", favs).apply()
}) { Text(if (favs.any { it.substringAfter("|") == server.address }) "★" else "☆", color = Color(0xFFFACC15), style = MaterialTheme.typography.titleLarge) }
''' + m[0], s)
    assert n == 1, n
    s, n = re.subn(r'( *)var text by remember', lambda m: m[1] + 'val prefs = remember { context.getSharedPreferences("blocknest", Context.MODE_PRIVATE) }\n' + m[1] + 'var favs by remember { mutableStateOf<Set<String>>(prefs.getStringSet("favs", emptySet())?.toSet() ?: emptySet()) }\n' + m[0], s)
    assert n == 1, n
    return s

edit(PKG + 'BlockNestServerList.kt', favorites)

# tampilan menu bawah: kapsul membulat, tombol aktif berwarna cyan
def bright_dock(s):
    def rep(a, b):
        nonlocal s
        assert s.count(a) == 1, (a, s.count(a))
        s = s.replace(a, b)
    rep('modifier = Modifier.fillMaxWidth().height(56.dp),',
        'modifier = Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 6.dp).height(56.dp), shape = androidx.compose.foundation.shape.RoundedCornerShape(28.dp),')
    rep('val color = if (selected) Color(0xFF4D96FF) else onCardColor()',
        'val color = if (selected) Color(0xFF06283D) else onCardColor()')
    rep('modifier = Modifier.weight(1f).fillMaxHeight().clickable(onClick = onClick),',
        'modifier = Modifier.weight(1f).fillMaxHeight().padding(4.dp).clip(androidx.compose.foundation.shape.RoundedCornerShape(24.dp)).background(if (selected) Color(0xFF5FE1F5) else Color.Transparent).clickable(onClick = onClick),')
    # taruh sebelum import pertama, bukan di dalam komentar lisensi
    imports = ['import androidx.compose.foundation.background', 'import androidx.compose.foundation.layout.padding', 'import androidx.compose.ui.draw.clip']
    add = ''.join(i + '\n' for i in imports if '\n' + i + '\n' not in s)
    at = s.index('\nimport ') + 1
    return s[:at] + add + s[at:]

edit(PKG + 'MainScreen.kt', bright_dock)

# pasang latar Natal baru, sekali saja
# penanda mengikuti isi bg.jpg: gambar diganti = otomatis terpasang lagi
import hashlib, os
if os.path.exists('bg.jpg'):
    bg_mark = '"bg_' + hashlib.md5(open('bg.jpg', 'rb').read()).hexdigest()[:8] + '"'
    def new_bg(s):
        assert '"bg_done"' in s
        return s.replace('"bg_done"', bg_mark)
    edit('path/PathManager.kt', new_bg)

# salju tertiup angin di halaman utama
snow_kt = '''package com.movtery.zalithlauncher.ui.screens.main

import androidx.compose.foundation.Canvas
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import kotlin.math.sin
import kotlin.random.Random

private class Flake(val x: Float, val y: Float, val speed: Float, val size: Float, val phase: Float)

@Composable
fun BlockNestSnow(modifier: Modifier = Modifier) {
    val flakes = remember { List(90) { Flake(Random.nextFloat(), Random.nextFloat(), 0.04f + Random.nextFloat() * 0.08f, 1.5f + Random.nextFloat() * 2.5f, Random.nextFloat() * 6.28f) } }
    var time by remember { mutableFloatStateOf(0f) }
    LaunchedEffect(Unit) {
        val start = withFrameNanos { it }
        while (true) withFrameNanos { time = (it - start) / 1_000_000_000f }
    }
    // Canvas tidak menangkap sentuhan, jadi tombol tetap bisa ditekan
    Canvas(modifier = modifier) {
        val wind = 0.06f * time + 0.025f * sin(time * 0.5f)
        flakes.forEach { f ->
            val y = (f.y + f.speed * time) % 1f
            val x = (f.x + wind * (0.5f + f.speed * 6f) + 0.01f * sin(time * 2f + f.phase)) % 1f
            val s = f.size * density
            drawRect(Color.White.copy(alpha = 0.85f), Offset((if (x < 0f) x + 1f else x) * size.width, y * size.height), Size(s, s))
        }
    }
}
'''
open(J + PKG + 'BlockNestSnow.kt', 'w', encoding='utf-8').write(snow_kt)

def snow(s):
    k = 'if (showServers) BlockNestServerList(Modifier.fillMaxSize())\n'
    assert s.count(k) == 1
    return s.replace(k, k + '                if (inLauncherScreen && !showServers && !showProfile) BlockNestSnow(Modifier.fillMaxSize())\n')

edit(PKG + 'MainScreen.kt', snow)

# panel teman di halaman utama
def friends_panel(s):
    k = 'if (showServers) BlockNestServerList(Modifier.fillMaxSize())\n'
    assert s.count(k) == 1
    return s.replace(k, k + '                if (inLauncherScreen && !showServers && !showProfile) BlockNestFriends(Modifier.fillMaxSize())\n')

edit(PKG + 'MainScreen.kt', friends_panel)

# buka karakter 3D halaman utama supaya bisa dipakai di Profile
def model(s):
    assert 'private fun PetModelContent(' in s
    return s + '''
@Composable
fun BlockNestModel(modifier: Modifier = Modifier) {
    PetModelContent(dockedSide = ActionMenuSide.END, modifier = modifier)
}
'''

edit('ui/screens/content/LauncherScreen.kt', model)
