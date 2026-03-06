/**
 * YT 深度閱讀 — 前端主邏輯
 * 全局工具函數與共用元件
 */

// === 全局工具函數 ===

/**
 * 格式化日期
 */
function formatDate(iso) {
    if (!iso) return '';
    const d = new Date(iso);
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    const h = String(d.getHours()).padStart(2, '0');
    const min = String(d.getMinutes()).padStart(2, '0');
    return `${y}/${m}/${day} ${h}:${min}`;
}

/**
 * 格式化檔案大小
 */
function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

/**
 * 格式化時間長度
 */
function formatDuration(seconds) {
    if (!seconds) return '-';
    if (seconds < 60) return seconds + '秒';
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m}分${s}秒`;
}

/**
 * HTML 轉義
 */
function escapeHtml(str) {
    if (!str) return '';
    const el = document.createElement('div');
    el.textContent = str;
    return el.innerHTML;
}

/**
 * 防抖
 */
function debounce(fn, ms) {
    let timer;
    return (...args) => {
        clearTimeout(timer);
        timer = setTimeout(() => fn(...args), ms);
    };
}

// === 側邊欄高亮 ===
document.addEventListener('DOMContentLoaded', () => {
    // 頁面載入動畫
    document.body.classList.add('loaded');
});
