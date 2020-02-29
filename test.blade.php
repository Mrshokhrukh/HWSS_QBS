<style>
    /* Add custom styles for the search bar and card layout */
    .search-bar {
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 20px;
    }

    .form-control,
    .form-select {
        flex: 1;
        margin-right: 5px;
    }

    /* Ensure buttons have consistent height and vertical alignment */
    .btn {
        height: 100%;
        align-self: flex-start;
    }

    .search-bar input[type="text"] {
        margin-right: 10px;
    }

    .search-bar button {
        margin-left: 10px;
    }

    .card-icon {
        flex: 0 0 auto;
        margin-right: 10px;
        font-size: 3rem;
        color: #007bff;
    }

    .card-content {
        flex: 1 1 auto;
    }

    .search-bar {
        margin-bottom: 4rem;
    }

    #search-input {
        margin-bottom: 0;
    }
</style>

<div class="container">
    <div class="search-bar mt-4 mb-4">
        <div class="input-group">
            <input type="text" id="search-input" placeholder="Search" class="form-control">
            <select id="parliament-filter" class="form-select">
                <option value="">All Parliaments</option>
            </select>
            <select id="session-filter" class="form-select">
                <option value="">All Sessions</option>
            </select>
            <button id="search-button" class="btn btn-primary">Search</button>
            <button id="reset-button" style="display: none;" class="btn btn-secondary">Reset</button>
        </div>
    </div>

    <!-- Add a message container for the "Showing xx out of yy (total)" message -->
    <div id="message-container" class="mb-4"></div>

    <div id="cards-container" class="row"></div>
</div>
<script defer="">
    document.addEventListener("DOMContentLoaded", async () => {
        const cardsContainer = document.getElementById("cards-container");
        const searchInput = document.getElementById("search-input");
        const parliamentDropdown = document.getElementById("parliament-filter");
        const sessionDropdown = document.getElementById("session-filter");
        const searchButton = document.getElementById("search-button");
        const resetButton = document.getElementById("reset-button");
        const messageContainer = document.getElementById("message-container"); // Message container

        // Initialize total count variable
        let totalCount = 0;

        const fetchData = async (url) => {
            const response = await fetch(url);
            if (!response.ok) {
                throw new Error(`Failed to fetch data (${response.status} ${response.statusText})`);
            }
            return response.json();
        };

        // Function to update the "Showing xx out of yy (total)" message
        const updateMessage = (filteredCount, totalCount) => {
            messageContainer.innerHTML = `Showing ${filteredCount} out of ${totalCount} (total)`;
        };

        const renderFallbackMessage = (message) => {
            cardsContainer.innerHTML = `<div class="text-center"><h3>:(</h3> ${message}</div>`;
        };

        try {

            const initialData = await fetchData("https://parliament.bt/api/v1/topics/17/page/1/count");
            totalCount = initialData.total;

            cardsContainer.innerHTML = "<div class='text-center'>Loading...</div>";

            const data = await fetchData("https://parliament.bt/api/v1/topics/17/page/1/count");
            const topics = data.topics;
            const desiredCategoryTitle = "Acts";

            const filteredTopics = topics.filter(topic =>
                topic.Joined_categories.some(category => category.title === desiredCategoryTitle)
            );

            const desiredParliament = "Third Parliament"; // Specify the desired parliament

            const filteredTopicsForParliament = filteredTopics.filter(topic =>
                topic.Joined_categories.some(category => category.title === desiredParliament)
            );

            if (filteredTopicsForParliament.length === 0) {
                renderFallbackMessage(
                    `Looks like we don't have any documents for "${desiredParliament}" yet.`);
            } else {
                const sanitizeAndTruncate = (html, maxLength) => {
                    const tempElement = document.createElement("div");
                    tempElement.innerHTML = html;
                    const sanitizedText = tempElement.textContent || tempElement.innerText || "";
                    return sanitizedText.length > maxLength ?
                        `${sanitizedText.substring(0, maxLength)}...` : sanitizedText;
                };

                const renderCards = (filteredData) => {
                    cardsContainer.innerHTML = "";

                    filteredData.forEach(topic => {
                        const card = document.createElement("div");
                        card.classList.add("col-md-6");
                        card.innerHTML = `
                        <div class="card mb-4">
                            <div class="row">
                                <div class="col-md-4 d-flex align-items-center justify-content-center">
                                    <i class="far fa-file-pdf fa-3x text-primary"></i>
                                </div>
                                <div class="col-md-8">
                                    <div class="card-body">
                                        <h5 class="card-title text-capitalize">${sanitizeAndTruncate(topic.title, 50)}</h5>
                                        <div class="card-text text-lowercase">${sanitizeAndTruncate(topic.details, 100)}</div>
                                        <div class="card-text">${topic.Joined_categories.map(category => `
                                            <span class="badge text-secondary mr-1">
                                                <i class="fas fa-tag"></i> ${category.title}
                                            </span>`).join('')}
                                        </div>
                                        <a class="btn btn-primary my-2" href="${topic.downloadLink}" target="_blank">Download</a>
                                    </div>
                                </div>
                            </div>
                        </div>`;

                        fetchData(`https://parliament.bt/api/v1/${topic.href}`)
                            .then(topicData => {
                                const attachFiles = topicData.topic[0].attach_files;
                                if (attachFiles && attachFiles.length > 0) {
                                    card.querySelector(".btn").href = attachFiles[0].url;
                                }
                            });

                        cardsContainer.appendChild(card);
                    });
                };

                renderCards(filteredTopics);

                searchButton.addEventListener("click", () => {
                    const searchValue = searchInput.value.toLowerCase();
                    const selectedParliament = parliamentDropdown.value;
                    const selectedSession = sessionDropdown.value;

                    const filteredData = topics.filter(topic => {
                        const searchMatch = topic.title.toLowerCase().includes(
                                searchValue) ||
                            topic.details.toLowerCase().includes(searchValue);
                        const parliamentMatch = selectedParliament === "" || topic
                            .Joined_categories
                            .some(category => category.title === selectedParliament);
                        const sessionMatch = selectedSession === "" || topic
                            .Joined_categories
                            .some(category => category.title === selectedSession);
                        const categoryMatch = topic.Joined_categories
                            .some(category => category.title ===
                                desiredCategoryTitle); // Use the desiredCategoryTitle here

                        return searchMatch && parliamentMatch && sessionMatch &&
                            categoryMatch;
                    });

                    if (filteredData.length === 0) {
                        renderFallbackMessage(
                            `Looks like there isn't any result for your searched term: "${searchValue}"`
                        );
                    } else {
                        cardsContainer.innerHTML = "<div class='text-center'>Loading...</div>";
                        setTimeout(() => {
                            renderCards(filteredData); // Render cards with filtered data
                        }, 500);
                    }

                    updateMessage(filteredData.length, filteredTopicsForParliament.length);

                    resetButton.style.display = "block";
                });


                resetButton.addEventListener("click", () => {
                    searchInput.value = "";
                    parliamentDropdown.value = desiredParliament; // Reset dropdown value
                    sessionDropdown.value = "";

                    const filteredTopicsForParliament = filteredTopics.filter(topic =>
                        topic.Joined_categories.some(category => category.title ===
                            desiredParliament)
                    );

                    if (filteredTopicsForParliament.length === 0) {
                        renderFallbackMessage(
                            `Looks like we don't have any documents for "${desiredParliament}" yet.`
                        );
                    } else {
                        cardsContainer.innerHTML = "<div class='text-center'>Loading...</div>";
                        setTimeout(() => {
                            renderCards(
                                filteredTopicsForParliament
                            ); // Render cards with filtered data
                        }, 500);
                    }

                    updateMessage(filteredTopicsForParliament.length, filteredTopicsForParliament
                        .length);

                    resetButton.style.display = "none";
                });


                const parliamentTitles = [...new Set(topics.flatMap(topic => topic.Joined_categories
                    .filter(category => category.title.includes("Parliament"))
                    .map(category => category.title)))];

                const sessionTitles = [...new Set(topics.flatMap(topic => topic.Joined_categories
                    .filter(category => category.title.includes("Session"))
                    .map(category => category.title)))];

                parliamentTitles.forEach(parliamentTitle => {
                    const option = document.createElement("option");
                    option.value = parliamentTitle;
                    option.textContent = parliamentTitle;
                    parliamentDropdown.appendChild(option);
                });

                parliamentDropdown.value = desiredParliament; // Set default parliament value

                sessionTitles.forEach(sessionTitle => {
                    const option = document.createElement("option");
                    option.value = sessionTitle;
                    option.textContent = sessionTitle;
                    sessionDropdown.appendChild(option);
                });

                renderCards(filteredTopicsForParliament); // Render cards with filtered data

                updateMessage(filteredTopicsForParliament.length, filteredTopicsForParliament.length);
            }
        } catch (error) {
            alert(`An error occurred: ${error.message}`);
            console.error(`Error: ${error.message}`);
            if (error.response) {
                console.error(`Response status: ${error.response.status}`);
            }
            renderFallbackMessage(`Looks like we don't have any documents for the category yet.`);
        }
    });
</script>
