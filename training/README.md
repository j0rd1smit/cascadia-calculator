# Training
Everything around the models: datasets, labelling, training and evaluation. The site itself is in `frontend/`.

## Setup
Python 3.13 with uv. `uv sync` installs the scorer and its tests, add the groups you need: `training`, `export`, `label-studio`, `roboflow`, `notebooks`.
```bash
uv sync --group training --group export
source .venv/bin/activate
```

## Ingest new data
Make sure you have images in `new_data/01_raw`
```bash
invoke ingest-data
```

## Export label studio annotations
```bash
invoke export-label-studio-dataset
```


## Extract tile dataset
```bash
 invoke transform-to-single-tile-per-image-dataset \
  --dataset "cascadia-n" \
  --margin 0.1 \
  --fully-inside true
```


## Train
On this machine, on the GPU of a Mac (MPS) when there is one. Needs the `training` group.

Each run stores its best weights as the newest version in `models/<model name>/`, which export and evaluate use.
`--epochs 1` only checks that a run works, its fitness is near 0. Delete its version folder afterwards.
```bash
invoke train-tile-cropper --version 8
invoke train-object-masker --version 9
invoke train-habitat-masker --version 9
```

## Evaluate
```bash
invoke evaluate
```

## UI
### Visualize predictions
```bash
invoke start-prediction-visualizer
```

## Put the models into the site
To try them locally:
```bash
invoke export-onnx-models
```

To release them, with `gh` installed and logged in:
```bash
invoke release-models
```
It scores the labelled boards first and asks before it publishes. Then commit `frontend/models.json`: the site uses the new models once that is on `main`.

## Label studio

### Start label studio
```bash
docker compose up
```

### Setup label studio project
1. Go to `http://localhost:8080`
2. Create an account.
3. Create a new project.
4. Go to your [account settings](http://localhost:8080/user/account) and obtain your API key and store this as `LABEL_STUDIO_API_KEY` in your `.env` file.
5. Go to [Settings > Cloud Storage](http://localhost:8080/projects/1/settings/storage) and add the following configuration for source:
   1. Type: `Local files`
   2. Path: `/dataset/cascadia`
   3. Treat every bucket object as a source file: `True`
6. Go to [Settings > Labeling Interface](http://localhost:8080/projects/1/settings/labeling) and add the following configuration:
    ```xml
    <View>
      <Collapse>
        <Panel value="Tiles">
          <View>
            <Header value="Select the Tiles"/>
              <Image name="tile_image" value="$image" crosshair="true" zoomControl="true" smoothing="false" maxWidth="2048"/>
              <PolygonLabels name="tile_label" toName="tile_image" strokeWidth="1" pointSize="medium" opacity="0.5">
                <Label value="tile" background="red"/>
              </PolygonLabels>
    
          </View>
        </Panel>
      </Collapse>
      <Collapse>
        <Panel value="Objects">
          <View>
            <Header value="Select the Object (animal and key stone arrows)"/>
            <Image name="object_image" maxWidth="2048" crosshair="true" zoomControl="true" smoothing="false" value="$image"/>
            <PolygonLabels name="object_label" toName="object_image" strokeWidth="1" pointSize="medium" opacity="0.5">
              <Label value="arrow" background="purple"/>
              <Label value="bear" background="red"/>
              <Label value="fox" background="green"/>
              <Label value="hawk" background="yellow"/>
              <Label value="salmon" background="blue"/>
              <Label value="wapiti" background="cyan"/>
            </PolygonLabels>
          </View>
        </Panel>
      </Collapse>
    <Collapse>
        <Panel value="Habitats">
          <View>
                  <Header value="Select the Habitats"/>
    
              <Image name="habitat_image" maxWidth="2048" crosshair="true" zoomControl="true" smoothing="false" value="$image" zoom="true"/>
              <PolygonLabels name="habitat_label" toName="habitat_image" strokeWidth="1" pointSize="large" opacity="0.5">
                <Label value="forest" background="purple"/>
                <Label value="mountain" background="red"/>
                <Label value="prarie" background="green"/>
                <Label value="river" background="yellow"/>
                <Label value="wetland" background="blue"/>
              </PolygonLabels>
          </View>
        </Panel>
      </Collapse>
    </View>
    ```
