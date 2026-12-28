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
        title = { Text("Pilih jubah") },
        text = {
            Row(modifier = Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                val names = listOf("Natal", "Aurora", "Salju", "BlockNest", "Api", "Bulan")
                names.forEachIndexed { i, label ->
                    val picture = remember(i) {
                        BlockNestCape.load(context, i)?.let { BitmapFactory.decodeByteArray(it, 0, it.size) }
                            ?.let { Bitmap.createBitmap(it, 2, 2, 20, 32) }?.asImageBitmap()
                    }
                    Surface(onClick = { BlockNestCape.select(context, i); onDismiss() }, color = if (BlockNestCape.selected == i) Color(0xFF5FE1F5) else Color(0x22FFFFFF), shape = RoundedCornerShape(10.dp)) {
                        Column(modifier = Modifier.padding(6.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                            if (picture != null) Image(bitmap = picture, contentDescription = label, filterQuality = FilterQuality.None, modifier = Modifier.width(50.dp).height(80.dp))
                            Text(label, style = MaterialTheme.typography.labelSmall)
                        }
                    }
                }
            }
        },
        confirmButton = { TextButton(onClick = onDismiss) { Text("Tutup") } },
        dismissButton = { TextButton(onClick = { BlockNestCape.select(context, -1); onDismiss() }) { Text("Lepas jubah") } }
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
    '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',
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
        val tips = listOf("Tips: tutup aplikasi lain supaya lebih lancar", "Tips: versi lama lebih ringan di HP", "Tips: pertama kali memuat bisa lebih lama")

        Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
            if (picture != null) Image(bitmap = picture, contentDescription = null, contentScale = ContentScale.Crop, alpha = 0.35f, modifier = Modifier.fillMaxSize())
            Surface(modifier = Modifier.padding(16.dp).width(420.dp), color = Color(0xEB0E122C), contentColor = Color.White, shape = RoundedCornerShape(24.dp)) {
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
                        Text("Menyiapkan game…", style = MaterialTheme.typography.titleMedium)
                        Canvas(modifier = Modifier.fillMaxWidth().height(10.dp)) {
                            val round = CornerRadius(size.height / 2)
                            drawRoundRect(Color(0x33FFFFFF), cornerRadius = round)
                            drawRoundRect(Color(0xFF5FE1F5), Offset(size.width * 0.65f * bar, 0f), Size(size.width * 0.35f, size.height), round)
                        }
                        Text(tips[tip % tips.size], style = MaterialTheme.typography.bodySmall, color = Color(0xFFAAB4D2))
                        Text(listOfNotNull(versionName, versionInfo, renderer).distinct().joinToString(" · "), style = MaterialTheme.typography.labelMedium, color = Color(0xFF5FE1F5))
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
    s = night(s, '    FloatingBall(\n', '}\n\n@Composable\nprivate fun GameBallContent(')
    k = '            CustomAnimatedVisibility(\n                visible = showFps || showMemory\n            ) {\n                Spacer(Modifier.height(4.dp))\n            }\n            //帧率显示\n'
    assert s.count(k) == 1
    label = '            CustomAnimatedVisibility(\n                visible = showFps || showMemory\n            ) {\n                Text("BlockNest", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.primary)\n            }\n'
    return s.replace(k, label + k)

edit('ui/screens/game/elements/GameBall.kt', game_ball)
