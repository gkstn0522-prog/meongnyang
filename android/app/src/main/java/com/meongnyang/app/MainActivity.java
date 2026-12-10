package com.meongnyang.app;

import android.Manifest;
import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.webkit.PermissionRequest;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/**
 * 게임 본체는 GitHub Pages에 있고, 이 앱은 그걸 띄워주는 창입니다.
 * 게임을 수정해서 올리면 APK를 다시 설치하지 않아도 다음 실행 때 최신 버전이 열립니다.
 * 카메라 촬영(게임 안 카메라)과 갤러리 불러오기(관리자 모드)를 이어 줍니다.
 */
public class MainActivity extends Activity {

    private static final int BG = Color.parseColor("#2b2620");
    private static final int REQ_CAMERA = 1;
    private static final int REQ_FILE = 2;

    private WebView web;
    private boolean showingOffline = false;
    private PermissionRequest pendingPermission;
    private ValueCallback<Uri[]> pendingFile;

    private static final String OFFLINE_HTML =
        "<html><head><meta name='viewport' content='width=device-width,initial-scale=1'></head>"
        + "<body style='background:#f6f1e7;color:#2b2620;font-family:sans-serif;display:flex;flex-direction:column;"
        + "align-items:center;justify-content:center;height:90vh;text-align:center;padding:0 24px'>"
        + "<h2>인터넷에 연결할 수 없어요</h2>"
        + "<p style='color:#8a8072'>처음 실행할 때와 업데이트를 받을 때는 인터넷이 필요합니다.</p>"
        + "<a href='retry://go' style='margin-top:16px;padding:12px 24px;border-radius:10px;"
        + "background:#2b2620;color:#fffaf0;font-size:16px;text-decoration:none'>다시 시도</a></body></html>";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(Color.parseColor("#f6f1e7"));
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR);
        getWindow().setNavigationBarColor(Color.parseColor("#fffaf0"));

        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#f6f1e7"));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        setContentView(web);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);   // 세이브 데이터(localStorage) 저장
        s.setDatabaseEnabled(true);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        s.setMediaPlaybackRequiresUserGesture(false);  // 카메라 미리보기 자동 재생
        s.setTextZoom(100);

        web.setWebChromeClient(new WebChromeClient() {
            // 게임 안 카메라(getUserMedia) 권한
            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                runOnUiThread(() -> {
                    boolean wantsCamera = false;
                    for (String r : request.getResources()) {
                        if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(r)) wantsCamera = true;
                    }
                    if (!wantsCamera) { request.deny(); return; }
                    if (checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
                        request.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE});
                    } else {
                        pendingPermission = request;
                        requestPermissions(new String[]{Manifest.permission.CAMERA}, REQ_CAMERA);
                    }
                });
            }

            // 관리자 모드의 갤러리 불러오기
            @Override
            public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (pendingFile != null) pendingFile.onReceiveValue(null);
                pendingFile = callback;
                Intent i = new Intent(Intent.ACTION_GET_CONTENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("image/*");
                try {
                    startActivityForResult(Intent.createChooser(i, "사진 선택"), REQ_FILE);
                } catch (Exception e) {
                    pendingFile = null;
                    return false;
                }
                return true;
            }
        });

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
                Uri u = req.getUrl();
                if ("retry".equals(u.getScheme())) {
                    showingOffline = false;
                    view.loadUrl(BuildConfig.GAME_URL);
                    return true;
                }
                Uri game = Uri.parse(BuildConfig.GAME_URL);
                if (u.getHost() != null && u.getHost().equals(game.getHost())) return false;
                try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception ignored) { }
                return true;
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest req, WebResourceError err) {
                if (req.isForMainFrame() && !showingOffline) {
                    showingOffline = true;
                    view.loadDataWithBaseURL(null, OFFLINE_HTML, "text/html", "utf-8", null);
                }
            }
        });

        web.loadUrl(BuildConfig.GAME_URL);
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] perms, int[] results) {
        if (code == REQ_CAMERA && pendingPermission != null) {
            if (results.length > 0 && results[0] == PackageManager.PERMISSION_GRANTED) {
                pendingPermission.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE});
            } else {
                pendingPermission.deny();
            }
            pendingPermission = null;
        }
    }

    @Override
    protected void onActivityResult(int code, int result, Intent data) {
        if (code == REQ_FILE && pendingFile != null) {
            Uri[] picked = null;
            if (result == RESULT_OK && data != null && data.getData() != null) picked = new Uri[]{data.getData()};
            pendingFile.onReceiveValue(picked);
            pendingFile = null;
            return;
        }
        super.onActivityResult(code, result, data);
    }

    @Override
    public void onBackPressed() {
        // 열린 창이 있으면 게임이 닫고, 아니면 홈으로 나갑니다.
        web.evaluateJavascript("(function(){var m=document.querySelector('.modal');if(m){m.remove();return 1}return 0})()", v -> {
            if (!"1".equals(v)) moveTaskToBack(true);
        });
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (web != null) web.onResume();
    }

    @Override
    protected void onPause() {
        if (web != null) web.onPause();
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        if (web != null) web.destroy();
        super.onDestroy();
    }
}
