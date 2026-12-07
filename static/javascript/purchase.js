document.addEventListener('DOMContentLoaded', function () {
    function bindModalClose(modal) {
        modal.querySelectorAll('.close').forEach(function (element) {
            element.addEventListener('click', function () {
                modal.style.display = 'none';
            });
        });

        modal.addEventListener('click', function (event) {
            if (event.target === modal) {
                modal.style.display = 'none';
            }
        });
    }

    const itemModal = document.getElementById('item-modal');
    const itemForm = document.getElementById('item-form');
    const itemTitle = document.getElementById('item-modal-title');
    const itemId = document.getElementById('item-id');
    const itemName = document.getElementById('item-name');
    const itemDate = document.getElementById('item-date');

    if (itemModal && itemForm && itemTitle && itemId && itemName && itemDate) {
        bindModalClose(itemModal);

        function openItemModal(title, action, data) {
            itemTitle.textContent = title;
            itemForm.action = action;
            itemId.value = data.id || '';
            itemName.value = data.name || '';
            itemDate.value = data.date || '';
            itemModal.style.display = 'block';
        }

        const addButton = document.getElementById('add-item');
        if (addButton) {
            addButton.addEventListener('click', function () {
                openItemModal('Новая позиция', '/purchase/add-item', {});
            });
        }

        document.querySelectorAll('.row-edit').forEach(function (button) {
            button.addEventListener('click', function () {
                openItemModal('Изменить позицию', '/purchase/update-item', {
                    id: button.dataset.itemId,
                    name: button.dataset.itemName,
                    date: button.dataset.itemDate,
                });
            });
        });
    }

    const deleteModal = document.getElementById('delete-item-modal');
    const deleteId = document.getElementById('delete-item-id');
    const deleteName = document.getElementById('delete-item-name');

    if (deleteModal && deleteId && deleteName) {
        bindModalClose(deleteModal);

        document.querySelectorAll('.row-delete').forEach(function (button) {
            button.addEventListener('click', function () {
                deleteId.value = button.dataset.itemId || '';
                deleteName.textContent = button.dataset.itemName || '';
                deleteModal.style.display = 'block';
            });
        });
    }
});
