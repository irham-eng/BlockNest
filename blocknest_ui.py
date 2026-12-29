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
import com.movtery.zalithlauncher.R
import com.movtery.zalithlauncher.ui.screens.content.BlockNestCape
import androidx.compose.ui.res.painterResource
import androidx.compose.foundation.horizontalScroll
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
private fun PillButton(text: String, modifier: Modifier = Modifier, primary: Boolean = false, enabled: Boolean = true, icon: Int? = null, onClick: () -> Unit) {
    Button(
        onClick = onClick,
        enabled = enabled,
        contentPadding = PaddingValues(horizontal = 12.dp),
        modifier = modifier,
        shape = RoundedCornerShape(12.dp),
        colors = ButtonDefaults.buttonColors(containerColor = if (primary) Color(0xFF5FE1F5) else Color(0x33FFFFFF), contentColor = if (primary) Color(0xFF06283D) else Color.White)
    ) {
        if (icon != null) {
            Icon(painterResource(icon), contentDescription = null, modifier = Modifier.size(18.dp))
            Spacer(Modifier.width(6.dp))
        }
        Text(text, maxLines = 1)
    }
}

@Composable
private fun CapeDialog(onDismiss: () -> Unit) {
    val context = LocalContext.current
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Choose a cape") },
        text = {
            Row(modifier = Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                val names = listOf("Christmas", "Aurora", "Snow", "BlockNest", "Fire", "Moon")
                names.forEachIndexed { i, label ->
                    val picture = remember(i) {
                        BlockNestCape.load(context, i)?.let { BitmapFactory.decodeByteArray(it, 0, it.size) }
                            ?.let { val u = it.width / 64; Bitmap.createBitmap(it, u, u, 10 * u, 16 * u) }?.asImageBitmap()
                    }
                    Surface(onClick = { BlockNestCape.select(context, i); onDismiss() }, color = if (BlockNestCape.selected == i) Color(0xFF5FE1F5) else Color(0x22FFFFFF), shape = RoundedCornerShape(10.dp)) {
                        Column(modifier = Modifier.padding(6.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                            if (picture != null) Image(bitmap = picture, contentDescription = label, filterQuality = if (i == 3) FilterQuality.Medium else FilterQuality.None, modifier = Modifier.width(50.dp).height(80.dp))
                            Text(label, style = MaterialTheme.typography.labelSmall)
                        }
                    }
                }
            }
        },
        confirmButton = { TextButton(onClick = onDismiss) { Text("Close") } },
        dismissButton = { TextButton(onClick = { BlockNestCape.select(context, -1); onDismiss() }) { Text("Remove cape") } }
    )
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
    var choosingCape by remember { mutableStateOf(false) }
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
                    Appear(80, -180f) { PillButton("Overview", Modifier.fillMaxWidth(), primary = true, icon = R.drawable.ic_bn_overview) {} }
                    Appear(140, -180f) { PillButton("Edit profile", Modifier.fillMaxWidth(), icon = R.drawable.ic_bn_edit) { editing = true } }
                    Appear(200, -180f) { PillButton("Change skin", Modifier.fillMaxWidth(), icon = R.drawable.ic_bn_skin) { onSwitchAccount() } }
                    Appear(260, -180f) { PillButton("Cape", Modifier.fillMaxWidth(), icon = R.drawable.ic_bn_cape) { choosingCape = true } }
                    Appear(320, -180f) { PillButton("Switch account", Modifier.fillMaxWidth(), icon = R.drawable.ic_bn_swap) { onSwitchAccount() } }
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
                    var arrived by remember { mutableStateOf(false) }
                    LaunchedEffect(Unit) { arrived = true }
                    val enter by animateFloatAsState(if (arrived) 1f else 0f, spring(dampingRatio = 0.5f, stiffness = 120f), label = "enter")
                    BlockNestModel(modifier = Modifier.fillMaxSize().padding(bottom = 20.dp).graphicsLayer {
                        translationY = (bob - 0.5f) * 14.dp.toPx() + (1f - enter) * 120.dp.toPx()
                        scaleX = 0.7f + 0.3f * enter
                        scaleY = 0.7f + 0.3f * enter
                        alpha = enter.coerceIn(0f, 1f)
                    })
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

        if (choosingCape) CapeDialog { choosingCape = false }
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
    for old, new in (('    dockedSide: ActionMenuSide,\n    modifier: Modifier = Modifier,\n) {\n    val account',
                      '    dockedSide: ActionMenuSide,\n    modifier: Modifier = Modifier,\n    rotate: Boolean = false,\n) {\n    val account'),
                     ('dragYaw = false', 'dragYaw = rotate'),
                     ('cape = capeBytes,', 'cape = blockNestCape() ?: capeBytes,')):
        assert s.count(old) == 1, old
        s = s.replace(old, new)
    return s + '''
@Composable
fun BlockNestModel(modifier: Modifier = Modifier) {
    PetModelContent(dockedSide = ActionMenuSide.END, modifier = modifier, rotate = true)
}
'''

edit('ui/screens/content/LauncherScreen.kt', model)

# ---------- jubah dan ikon menu ----------
import base64
CAPES = [
    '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IiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIvLvzf8Pop2qqfPjvDUAAAAASUVORK5CYII=',
    'iVBORw0KGgoAAAANSUhEUgAAAIAAAABACAYAAADS1n9/AAAH8ElEQVR42u2a2W9dRx3HPzNzzrmb18SOmzppEidtaBp1SxeqLK2CY8dJo/YBtSpC5AEqQOIRiT8AwSO8szwhJCokWqBqncYQNRXdC20hW12aFCdx6niJ772+99xz5szw4Int8HyPhNT5vFx50fdId37f33ZG4PjOUNnyf8yvPmsIPG1H+q/gy4246fy/TKVEQtC0FgUYYL1S1IwhEoK6MSggA0pCYIFQCJrGoNzfC0IwOjLCWxMTPDyoyEP3o1bLZ4I8MkAgBL1K8dzYGN1KsTUMefrwYbZHERUp+d7Ro3QrxUAQ8PWxMXZEEd1ScvzoUTqlZFMY8tzYGGdPnaJhV6tJXrqeNmeAiamU40eO8MKrr9KnFLG13B4ETGtNQQhqxlB0Tu6QEmMtvUqxaAwANWPokBJtLXVj2LspIA/dc0niM0AeGUABL42PrxxKQQga7nAM0Ckli8ZQkZKmMfQHwUoaT6ylJASxMTw1Okq25gF56XraHAAta6lISebSdsNalBBoQABL1lKSkqb7vKY1UgiWnFNvuJr9hxMnUGsekJeup80BUBCCvcPDhEIQW0u3lMxnGQV3WJFz4k0H9wcBxloEkFpLpzvkkhC3ODUvXU+bAyADTk9MUDeGTndIvUrRshYDLBlD6LryQAhmtEa5NC6FoOrS9mPDwwRitUznpevJYQqIrV2p1aEQzGcZofvSlXNgh5RIIShKSd0YrHNq2dXwUydP0nDpO09dTw49wOjICA1rkUJghaBLKW4Yg7aWzFqEO8QM0EBZKVLAAlX3e+MONW9dT5sDQAB/OnGCoqvJCqgbQ0lKWu7wtPs01t7yfxqoSElqLU+OjqLXzOt56XraHADaWiLXfQdCkDrXjY/18Pax9STWksHy4QjBQpYRSknLpfm6MQRSLnfra5yal66nzQEgheDAoUOUneMEkFhLT0FyvqoRgLWWTtfAlaUkdksaay2hEKTOuekap+al62lzAKTWMvHaayRA0R1WWUrem03Y2RnQcvN7bO0t8/ySq9EtY4ik5PFDh4jWODUvXU+7N4FCkLp03XDdetNaHt5YYD5Z/jl1jtRuadNy3T1A5Lr1NyYmaK5xal66nvYQrHXqM2NjvDQ+TnBzN68UczXNQFHy6/1dZBZSYzk4UGDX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',
]
os.makedirs('ZalithLauncher/src/main/assets/capes', exist_ok=True)
for i, data in enumerate(CAPES):
    open('ZalithLauncher/src/main/assets/capes/%d.png' % i, 'wb').write(base64.b64decode(data))

ICONS = {
    'overview': 'M3,3h8v8h-8zM13,3h8v8h-8zM3,13h8v8h-8zM13,13h8v8h-8z',
    'edit': 'M3,17.2V21h3.8L17.8,9.9l-3.8,-3.8zM20.7,7a1,1 0,0 0,0 -1.4l-2.3,-2.3a1,1 0,0 0,-1.4 0l-1.8,1.8 3.8,3.8z',
    'skin': 'M8,3h8l6,5 -3,3 -2,-1.5V21H7V9.5L5,11 2,8z',
    'cape': 'M7,3h10l4,18 -5,-1.5 -4,2 -4,-2 -5,1.5z',
    'swap': 'M3,7h13V4l6,4.5 -6,4.5v-3H3zM21,17H8v3l-6,-4.5L8,11v3h13z',
}
for name, path in ICONS.items():
    open('ZalithLauncher/src/main/res/drawable/ic_bn_%s.xml' % name, 'w', encoding='utf-8').write(
        '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" '
        'android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#FFFFFFFF" android:pathData="%s"/></vector>' % path)

cape_kt = '''package com.movtery.zalithlauncher.ui.screens.content

import android.content.Context
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext

object BlockNestCape {
    var selected by mutableIntStateOf(-2)

    fun load(context: Context, index: Int): ByteArray? =
        runCatching { context.assets.open("capes/" + index + ".png").use { it.readBytes() } }.getOrNull()

    fun select(context: Context, index: Int) {
        selected = index
        context.getSharedPreferences("blocknest", Context.MODE_PRIVATE).edit().putInt("cape", index).apply()
    }
}

@Composable
fun blockNestCape(): ByteArray? {
    val context = LocalContext.current
    LaunchedEffect(Unit) {
        if (BlockNestCape.selected == -2) BlockNestCape.selected = context.getSharedPreferences("blocknest", Context.MODE_PRIVATE).getInt("cape", -1)
    }
    val index = BlockNestCape.selected
    return remember(index) { if (index >= 0) BlockNestCape.load(context, index) else null }
}
'''
open(J + 'ui/screens/content/BlockNestCape.kt', 'w', encoding='utf-8').write(cape_kt)

# ---------- layar game: loading, tombol menu, latar Game Menu ----------
loading_kt = '''package com.movtery.zalithlauncher.ui.screens.game

import android.graphics.BitmapFactory
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.*
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.draw.clip
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.delay
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

@Composable
fun BlockNestLoading(
    versionName: String,
    versionInfo: String?,
    renderer: String?,
    visible: Boolean,
    onClose: () -> Unit,
    modifier: Modifier = Modifier,
) {
    AnimatedVisibility(visible = visible, enter = fadeIn(), exit = fadeOut(), modifier = modifier) {
        val context = LocalContext.current
        val picture = remember {
            runCatching { context.assets.open("bg.jpg").use { BitmapFactory.decodeStream(it) } }.getOrNull()?.asImageBitmap()
        }
        val loop = rememberInfiniteTransition(label = "bn")
        val spin by loop.animateFloat(0f, (2 * PI).toFloat(), infiniteRepeatable(tween(3500, easing = LinearEasing)), label = "spin")
        val bar by loop.animateFloat(0f, 1f, infiniteRepeatable(tween(1600)), label = "bar")
        var tip by remember { mutableIntStateOf(0) }
        LaunchedEffect(Unit) { while (true) { delay(3000); tip++ } }
        val tips = listOf("Tip: close other apps for smoother play", "Tip: older versions run lighter on phones", "Tip: the first load can take longer")

        Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
            if (picture != null) Image(bitmap = picture, contentDescription = null, contentScale = ContentScale.Crop, alpha = 0.35f, modifier = Modifier.fillMaxSize())
            Surface(modifier = Modifier.padding(start = 16.dp, end = 16.dp, top = 56.dp, bottom = 8.dp).width(420.dp), color = Color(0x990E122C), contentColor = Color.White, shape = RoundedCornerShape(24.dp), border = androidx.compose.foundation.BorderStroke(1.5.dp, Color(0x995FE1F5))) {
                Box {
                    Column(
                        modifier = Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(horizontal = 32.dp, vertical = 16.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        // logo BlockNest: melayang, berdenyut, dikelilingi cincin berputar
                        Box(modifier = Modifier.size(104.dp), contentAlignment = Alignment.Center) {
                            Canvas(modifier = Modifier.fillMaxSize()) {
                                val deg = spin * 180f / PI.toFloat()
                                val line = Stroke(width = 4.dp.toPx(), cap = StrokeCap.Round)
                                drawArc(Color(0xFF2B8CFF), deg, 110f, false, style = line)
                                drawArc(Color(0xFFFF4A5A), deg + 180f, 110f, false, style = line)
                            }
                            Image(
                                painter = painterResource(com.movtery.zalithlauncher.R.drawable.img_launcher),
                                contentDescription = null,
                                modifier = Modifier.size(76.dp).graphicsLayer {
                                    translationY = sin(spin * 2) * 3.dp.toPx()
                                    scaleX = 1f + 0.06f * sin(spin * 2)
                                    scaleY = 1f + 0.06f * sin(spin * 2)
                                }.clip(RoundedCornerShape(18.dp))
                            )
                        }
                        Text("Preparing game…", style = MaterialTheme.typography.titleMedium)
                        Canvas(modifier = Modifier.fillMaxWidth().height(10.dp)) {
                            val round = CornerRadius(size.height / 2)
                            drawRoundRect(Color(0x33FFFFFF), cornerRadius = round)
                            drawRoundRect(Color(0xFF5FE1F5), Offset(size.width * 0.65f * bar, 0f), Size(size.width * 0.35f, size.height), round)
                        }
                        Text(tips[tip % tips.size], style = MaterialTheme.typography.bodySmall, color = Color(0xFFAAB4D2))
                        Text(listOfNotNull(versionName, renderer).distinct().joinToString(" · "), style = MaterialTheme.typography.labelMedium, color = Color(0xFF5FE1F5))
                        Text("BlockNest · unofficial mod of Zalith Launcher 2", style = MaterialTheme.typography.labelSmall, color = Color(0xFF8A91A8))
                    }
                    TextButton(onClick = onClose, modifier = Modifier.align(Alignment.TopEnd)) { Text("✕", color = Color.White) }
                }
            }
        }
    }
}
'''
open(J + 'ui/screens/game/BlockNestLoading.kt', 'w', encoding='utf-8').write(loading_kt)

def game_screen(s):
    pattern = r'GameInfoBox\(\n( +)modifier = Modifier\n +\.align\(Alignment\.Center\)\n +\.padding\(all = 16\.dp\),\n'
    s, n = re.subn(pattern, lambda m: 'BlockNestLoading(\n' + m[1] + 'modifier = Modifier.fillMaxSize(),\n', s)
    assert n == 1, n
    old = 'renderer = version.rendererInfo,'
    assert s.count(old) == 1
    return s.replace(old, 'renderer = version.rendererInfo?.name,')

edit('ui/screens/game/GameScreen.kt', game_screen)

# warna gelap kebiruan + cyan, fitur dan tombol tetap sama
NIGHT = """MaterialTheme.colorScheme.copy(
        primary = androidx.compose.ui.graphics.Color(0xFF5FE1F5),
        onPrimary = androidx.compose.ui.graphics.Color(0xFF06283D),
        background = androidx.compose.ui.graphics.Color(0xF20E122C),
        surface = androidx.compose.ui.graphics.Color(0xF20E122C),
        surfaceVariant = androidx.compose.ui.graphics.Color(0xFF232A52),
        surfaceContainerLowest = androidx.compose.ui.graphics.Color(0xFF0E122C),
        surfaceContainerLow = androidx.compose.ui.graphics.Color(0xFF12173A),
        surfaceContainer = androidx.compose.ui.graphics.Color(0xFF161C40),
        surfaceContainerHigh = androidx.compose.ui.graphics.Color(0xFF1D2450),
        surfaceContainerHighest = androidx.compose.ui.graphics.Color(0xFF252D5C),
        onSurface = androidx.compose.ui.graphics.Color.White,
        onBackground = androidx.compose.ui.graphics.Color.White,
        onSurfaceVariant = androidx.compose.ui.graphics.Color(0xFFC5D4F5)
    )"""

def night(s, start, end):
    assert s.count(start) == 1, start
    a = s.index(start)
    b = s.index(end, a)
    body = s[a:b].rstrip()
    # bungkus pemanggilan dengan warna BlockNest
    return s[:a] + '    MaterialTheme(colorScheme = ' + NIGHT + ') {\n' + body + '\n    }\n' + s[b:]

def game_menu(s):
    return night(s, '    DualMenuSubscreen(\n        state = state,', '}\n\n@Composable\nprivate fun GameActionContent(')

edit('ui/screens/game/elements/GameMenuSubscreen.kt', game_menu)

def game_ball(s):
    # kapsul BlockNest seperti di video contoh; geser dan ketuk tetap dari FloatingBall
    a = s.index('    val fps = gameFps()\n')
    b = s.index('@Composable\nprivate fun ColumnScope.CustomAnimatedVisibility(')
    body = '''    val fps = gameFps()
    val history = fpsHistory()
    val context = androidx.compose.ui.platform.LocalContext.current
    var ram by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf("") }
    androidx.compose.runtime.LaunchedEffect(showMemory) {
        val manager = context.getSystemService(android.content.Context.ACTIVITY_SERVICE) as android.app.ActivityManager
        val info = android.app.ActivityManager.MemoryInfo()
        while (showMemory) {
            manager.getMemoryInfo(info)
            val gb = 1024f * 1024f * 1024f
            ram = "RAM " + String.format(java.util.Locale.US, "%.1f/%.1f GB", (info.totalMem - info.availMem) / gb, info.totalMem / gb)
            kotlinx.coroutines.delay(1000)
        }
    }
    val cyan = androidx.compose.ui.graphics.Color(0xFF5FE1F5)
    val shape = androidx.compose.foundation.shape.RoundedCornerShape(24.dp)
    Row(
        modifier = Modifier
            .background(androidx.compose.ui.graphics.Color(0xEB0E122C), shape)
            .border(1.5.dp, cyan, shape)
            .padding(horizontal = 14.dp, vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Row(verticalAlignment = Alignment.Bottom, modifier = Modifier.height(18.dp)) {
            listOf(8, 13, 18).forEach { h ->
                Box(Modifier.padding(end = 2.dp).width(4.dp).height(h.dp).background(cyan))
            }
        }
        Spacer(Modifier.width(8.dp))
        Column {
            Text("BlockNest", style = MaterialTheme.typography.labelMedium, color = androidx.compose.ui.graphics.Color.White)
            val line = listOfNotNull(fps?.let { "FPS " + it }, ram.takeIf { showMemory && it.isNotEmpty() }).joinToString(" · ")
            if (line.isNotEmpty()) Text(line, style = MaterialTheme.typography.labelSmall, color = androidx.compose.ui.graphics.Color(0xFFAAB4D2))
            if (fps != null && fpsDisplayMode == FpsDisplayMode.CHART) {
                FpsChart(history = history, fpsMax = fpsMax(), fpsMin = fpsMin())
            }
        }
        Spacer(Modifier.width(10.dp))
        Text(if (opened) "▴" else "▾", color = cyan)
    }
}

'''
    s = s[:a] + body + s[b:]
    add = ''.join(i + '\n' for i in ('import androidx.compose.foundation.background', 'import androidx.compose.foundation.border',
                                    'import androidx.compose.runtime.getValue', 'import androidx.compose.runtime.setValue'))
    at = s.index('\nimport ') + 1
    return s[:at] + add + s[at:]

edit('ui/screens/game/elements/GameBall.kt', game_ball)

# ---------- tombol bahasa dipindah dari Settings ke halaman utama ----------
open('ZalithLauncher/src/main/res/drawable/ic_bn_globe.xml', 'w', encoding='utf-8').write(
    '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" '
    'android:viewportWidth="24" android:viewportHeight="24"><path android:strokeColor="#FFFFFFFF" android:strokeWidth="1.8" android:fillColor="#00000000" '
    'android:pathData="M12,3a9,9 0,1 0,0 18a9,9 0,1 0,0 -18zM3,12h18M12,3c-5,4.5 -5,13.5 0,18c5,-4.5 5,-13.5 0,-18"/></vector>')

language_kt = '''package com.movtery.zalithlauncher.ui.screens.main

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import com.movtery.zalithlauncher.R
import com.movtery.zalithlauncher.setting.LauncherSettings
import com.movtery.zalithlauncher.setting.enums.AppLanguage
import com.movtery.zalithlauncher.setting.enums.applyLanguage

@Composable
fun BlockNestLanguage(modifier: Modifier = Modifier) {
    var open by remember { mutableStateOf(false) }
    val current = LauncherSettings.launcherLanguage.state

    @Composable
    fun name(language: AppLanguage): String =
        if (language == AppLanguage.FOLLOW_SYSTEM) "Follow system" else stringResource(language.textRes)

    Box(modifier = modifier) {
        Surface(
            onClick = { open = true },
            color = Color(0xD90E122C),
            contentColor = Color.White,
            shape = RoundedCornerShape(20.dp),
            border = BorderStroke(1.5.dp, Color(0xFF5FE1F5))
        ) {
            Row(modifier = Modifier.padding(horizontal = 14.dp, vertical = 6.dp), verticalAlignment = Alignment.CenterVertically) {
                Icon(painterResource(R.drawable.ic_bn_globe), contentDescription = null, modifier = Modifier.size(18.dp), tint = Color(0xFF5FE1F5))
                Spacer(Modifier.width(6.dp))
                Text(name(current) + " ▾", style = MaterialTheme.typography.labelLarge, maxLines = 1)
            }
        }
        DropdownMenu(expanded = open, onDismissRequest = { open = false }) {
            AppLanguage.entries.forEach { language ->
                DropdownMenuItem(
                    text = { Text(name(language) + if (language == current) "  ✓" else "") },
                    onClick = {
                        open = false
                        LauncherSettings.launcherLanguage.save(language)
                        applyLanguage(language)
                    }
                )
            }
        }
    }
}
'''
open(J + PKG + 'BlockNestLanguage.kt', 'w', encoding='utf-8').write(language_kt)

def language_button(s):
    k = '                if (inLauncherScreen && !showServers && !showProfile) BlockNestFriends('
    assert s.count(k) == 1
    add = ('                if (inLauncherScreen && !showServers && !showProfile) Box(Modifier.fillMaxSize(), contentAlignment = Alignment.TopEnd) {\n'
           '                    BlockNestLanguage(Modifier.offset(y = (-36).dp).padding(end = 12.dp))\n'
           '                }\n')
    s = s.replace(k, add + k)
    imp = 'import androidx.compose.foundation.layout.offset\n'
    if '\n' + imp not in s:
        at = s.index('\nimport ') + 1
        s = s[:at] + imp + s[at:]
    return s

edit(PKG + 'MainScreen.kt', language_button)

def no_language_setting(s):
    pattern = r'\n +ListSettingsCard\(\n +modifier = Modifier\.fillMaxWidth\(\),\n +position = CardPosition\.Middle,\n +unit = LauncherSettings\.launcherLanguage,.*?applyLanguage\(it\)\n +\}\n +\)\n'
    s, n = re.subn(pattern, '', s, flags=re.S)
    assert n == 1, n
    return s

edit('ui/screens/content/settings/LauncherSettingsScreen.kt', no_language_setting)
