/**
 * 我的读书笔记
 * ------------------------------------------------------------------
 * 纯前端实现：HTML + CSS + 原生 JavaScript
 * 数据保存在浏览器 localStorage 中，刷新、关闭页面后重新打开都还在。
 */

(function () {
  'use strict';

  const STORAGE_KEY = 'reading-notes-v1';

  /** @type {Array<{id:number,title:string,content:string,author:string,createdAt:string,updatedAt:string}>} */
  let notes = [];
  let editingId = null;

  const els = {
    form: document.getElementById('note-form'),
    title: document.getElementById('note-title'),
    author: document.getElementById('note-author'),
    content: document.getElementById('note-content'),
    error: document.getElementById('form-error'),
    list: document.getElementById('note-list'),
    search: document.getElementById('search-input'),
    searchField: document.getElementById('search-field'),
    count: document.getElementById('note-count'),
  };

  /* ------------------------------ 数据层 ------------------------------ */

  function loadNotes() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      const parsed = raw ? JSON.parse(raw) : [];
      notes = Array.isArray(parsed) ? parsed.filter(isValidNote) : [];
    } catch (err) {
      console.warn('读取本地笔记失败，将从空列表开始：', err);
      notes = [];
    }
  }

  function saveNotes() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(notes));
    } catch (err) {
      console.warn('保存本地笔记失败：', err);
    }
  }

  function isValidNote(note) {
    return note && typeof note.id === 'number' && typeof note.title === 'string';
  }

  function nextId() {
    return notes.reduce((max, note) => Math.max(max, note.id), 0) + 1;
  }

  /* ------------------------------ 工具函数 ------------------------------ */

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function formatTime(isoString) {
    const date = new Date(isoString);
    if (Number.isNaN(date.getTime())) return '—';
    const pad = (n) => String(n).padStart(2, '0');
    return (
      `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ` +
      `${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`
    );
  }

  function currentKeyword() {
    return els.search.value.trim().toLowerCase();
  }

  function filteredNotes() {
    const keyword = currentKeyword();
    const field = els.searchField.value;
    if (!keyword) return notes;

    return notes.filter((note) => {
      const fields =
        field === 'all'
          ? [note.title, note.content, note.author]
          : [note[field] || ''];
      return fields.some((text) => String(text).toLowerCase().includes(keyword));
    });
  }

  /* ------------------------------ 渲染层 ------------------------------ */

  function render() {
    const visible = filteredNotes();
    const keyword = currentKeyword();

    els.list.innerHTML = visible.length
      ? visible.map((note) => renderRow(note)).join('')
      : renderEmptyRow(keyword);

    els.count.textContent = keyword
      ? `筛选出 ${visible.length} 条 / 共 ${notes.length} 条`
      : `共 ${notes.length} 条`;

    if (editingId !== null) {
      const titleInput = els.list.querySelector('.edit-input');
      if (titleInput) {
        titleInput.focus();
        titleInput.setSelectionRange(titleInput.value.length, titleInput.value.length);
      }
    }
  }

  function renderRow(note) {
    const editing = editingId === note.id;
    const title = escapeHtml(note.title);
    const content = escapeHtml(note.content);
    const author = escapeHtml(note.author);

    if (editing) {
      return `
        <tr class="editing-row" data-id="${note.id}">
          <td>${note.id}</td>
          <td>
            <input class="edit-input" type="text" value="${title}" maxlength="60"
                   aria-label="笔记标题">
          </td>
          <td>
            <textarea class="edit-textarea" rows="2" maxlength="1000"
                      aria-label="笔记内容">${content}</textarea>
          </td>
          <td>${author}</td>
          <td class="note-time">${formatTime(note.createdAt)}</td>
          <td class="note-time">${formatTime(note.updatedAt)}</td>
          <td>
            <button type="button" class="btn-mini btn-save" data-action="save">保存</button>
            <button type="button" class="btn-mini btn-cancel" data-action="cancel">取消</button>
          </td>
        </tr>`;
    }

    return `
      <tr data-id="${note.id}">
        <td>${note.id}</td>
        <td><span class="note-title">${title}</span></td>
        <td><span class="note-content" title="${content}">${content}</span></td>
        <td>${author}</td>
        <td class="note-time">${formatTime(note.createdAt)}</td>
        <td class="note-time">${formatTime(note.updatedAt)}</td>
        <td>
          <button type="button" class="btn-mini btn-edit" data-action="edit">编辑</button>
          <button type="button" class="btn-mini btn-delete" data-action="delete">删除</button>
        </td>
      </tr>`;
  }

  function renderEmptyRow(keyword) {
    const text = keyword
      ? `没有找到匹配「${escapeHtml(keyword)}」的笔记`
      : '还没有笔记，先在上方写下第一条吧。';
    return `<tr class="empty-row"><td colspan="7">${text}</td></tr>`;
  }

  /* ------------------------------ 业务操作 ------------------------------ */

  function handleSubmit(event) {
    event.preventDefault();

    const title = els.title.value.trim();
    const author = els.author.value.trim();
    const content = els.content.value.trim();

    if (!title || !content || !author) {
      els.error.textContent = '标题、内容、创建人都不能为空。';
      if (!title) els.title.focus();
      else if (!author) els.author.focus();
      else els.content.focus();
      return;
    }

    const now = new Date().toISOString();
    notes.unshift({
      id: nextId(),
      title,
      content,
      author,
      createdAt: now,
      updatedAt: now,
    });

    saveNotes();
    els.form.reset();
    els.error.textContent = '';
    editingId = null;
    render();
    els.title.focus();
  }

  function startEdit(id) {
    editingId = id;
    els.error.textContent = '';
    render();
  }

  function saveEdit(row) {
    const id = Number(row.dataset.id);
    const note = notes.find((item) => item.id === id);
    if (!note) return;

    const titleInput = row.querySelector('.edit-input');
    const contentInput = row.querySelector('.edit-textarea');
    const title = titleInput.value.trim();
    const content = contentInput.value.trim();

    if (!title || !content) {
      alert('标题和内容都不能为空。');
      return;
    }

    note.title = title;
    note.content = content;
    note.updatedAt = new Date().toISOString();

    saveNotes();
    editingId = null;
    render();
  }

  function deleteNote(id) {
    const note = notes.find((item) => item.id === id);
    if (!note) return;
    if (!window.confirm(`确定删除「${note.title}」这条笔记吗？删除后不可恢复。`)) return;

    notes = notes.filter((item) => item.id !== id);
    if (editingId === id) editingId = null;
    saveNotes();
    render();
  }

  function handleListClick(event) {
    const button = event.target.closest('button[data-action]');
    if (!button) return;

    const row = button.closest('tr[data-id]');
    if (!row) return;
    const id = Number(row.dataset.id);

    switch (button.dataset.action) {
      case 'edit':
        startEdit(id);
        break;
      case 'save':
        saveEdit(row);
        break;
      case 'cancel':
        editingId = null;
        render();
        break;
      case 'delete':
        deleteNote(id);
        break;
    }
  }

  function handleListKeydown(event) {
    if (editingId === null) return;

    if (event.key === 'Escape') {
      editingId = null;
      render();
      return;
    }

    if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {
      const row = event.target.closest('tr[data-id]');
      if (row) {
        event.preventDefault();
        saveEdit(row);
      }
    }
  }

  function handleFilterChange() {
    if (editingId !== null) {
      editingId = null;
    }
    els.error.textContent = '';
    render();
  }

  /* ------------------------------ 初始化 ------------------------------ */

  function init() {
    loadNotes();

    els.form.addEventListener('submit', handleSubmit);
    els.list.addEventListener('click', handleListClick);
    els.list.addEventListener('keydown', handleListKeydown);
    els.search.addEventListener('input', handleFilterChange);
    els.searchField.addEventListener('change', handleFilterChange);

    // 按创建时间倒序展示（新笔记在最上面）
    notes.sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
    render();
  }

  // 页面加载完成后再渲染，保证元素都已就绪
  window.addEventListener('load', init);
})();
